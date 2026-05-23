"""
Magnetic Lasso Tool - Magnetic lasso for precise lesion boundary tracing
Uses intelligent scissors algorithm for edge-snapping
Refactored to inherit from ShapeToolBase
"""

import cv2
import numpy as np
from ui.shape_tool_base import ShapeToolBase
from vision.edge_detector import EdgeDetector
from vision.intelligent_scissors import IntelligentScissors
from measurement.polygon_processor import PolygonProcessor


class MagneticLassoTool(ShapeToolBase):
    """Magnetic lasso tool with edge-snapping"""
    
    def __init__(self, image, edge_strength=0.5):
        """
        Initialize magnetic lasso tool
        
        Args:
            image: Captured image to annotate (BGR)
            edge_strength: Edge detection strength (0.0-1.0)
        """
        super().__init__(image)
        
        # Edge detection and intelligent scissors
        self.edge_detector = EdgeDetector()
        self.edge_detector.adjust_edge_strength(edge_strength)
        
        # Process image for edge detection
        edge_data = self.edge_detector.process_image(image)
        self.cost_map = edge_data["cost_map"]
        
        # Initialize intelligent scissors
        self.scissors = IntelligentScissors(self.cost_map)
        
        # Polygon processor
        self.polygon_processor = PolygonProcessor()
        
        # Lasso state
        self.anchor_points = []  # List of (x, y) anchor points
        self.current_path = []  # Current live-wire path
        self.closure_threshold = 15  # pixels
        
        # Visual settings
        self.color = (255, 255, 0)  # Cyan
        self.anchor_color = (255, 255, 255)  # White
        self.thickness = 2
        self.anchor_radius = 5
        
        # Undo stack
        self.undo_stack = []
        self.max_undo = 50
    
    def add_point(self, x, y):
        """
        Add an anchor point to the lasso path
        
        Args:
            x, y: Point coordinates
            
        Returns:
            bool: True if point was added
        """
        if self.is_finalized:
            return False
        
        # Snap to edge if we have anchor points
        if self.anchor_points:
            x, y = self.scissors.get_snap_point(x, y, search_radius=10)
        
        # Check if close to first point (auto-close)
        if len(self.anchor_points) >= 3:
            first_x, first_y = self.anchor_points[0]
            distance = np.sqrt((x - first_x)**2 + (y - first_y)**2)
            
            if distance <= self.closure_threshold:
                # Close the polygon
                self.finalize_shape()
                return True
        
        # Add to anchor points
        self.anchor_points.append((x, y))
        
        # Save to undo stack
        self._save_to_undo()
        
        return True
    
    def update_preview(self, x, y):
        """
        Update the live-wire path from last anchor to cursor
        
        Args:
            x, y: Current cursor position
        """
        if self.is_finalized or not self.anchor_points:
            self.current_path = []
            return
        
        # Simple straight line from last anchor to cursor for real-time performance
        last_x, last_y = self.anchor_points[-1]
        
        # Use Bresenham's line algorithm via OpenCV
        temp_img = np.zeros((self.height, self.width), dtype=np.uint8)
        cv2.line(temp_img, (int(last_x), int(last_y)), (int(x), int(y)), 255, 1)
        
        # Extract points along the line
        points = np.column_stack(np.where(temp_img > 0))
        if len(points) > 0:
            # Convert to (x, y) format
            self.current_path = [(int(p[1]), int(p[0])) for p in points]
        else:
            self.current_path = [(int(x), int(y))]
    
    def finalize_shape(self):
        """
        Complete the polygon and generate mask
        
        Returns:
            bool: True if successful
        """
        if len(self.anchor_points) < 3:
            return False
        
        # Close polygon
        closed_points = self.polygon_processor.close_polygon(self.anchor_points)
        
        # Validate
        validation = self.polygon_processor.validate_polygon(closed_points)
        
        if not validation["valid"]:
            return False
        
        # Generate mask
        self.mask = self.polygon_processor.create_mask(
            closed_points, (self.height, self.width)
        )
        
        self.is_finalized = True
        self.current_path = []
        
        return True
    
    def reset(self):
        """Reset the lasso tool"""
        self.anchor_points = []
        self.current_path = []
        self.is_finalized = False
        self.mask = None
        self.undo_stack = []
    
    def undo_last_point(self):
        """
        Remove the last anchor point
        
        Returns:
            bool: True if a point was removed
        """
        if not self.anchor_points or self.is_finalized:
            return False
        
        self.anchor_points.pop()
        self.current_path = []
        
        return True
    
    def _save_to_undo(self):
        """Save current state to undo stack"""
        state = {
            "anchor_points": self.anchor_points.copy(),
            "is_finalized": self.is_finalized
        }
        
        self.undo_stack.append(state)
        
        # Limit stack size
        if len(self.undo_stack) > self.max_undo:
            self.undo_stack.pop(0)
    
    def get_state(self):
        """
        Get current state information
        
        Returns:
            dict: State information
        """
        return {
            "tool_name": "Magnetic Lasso",
            "num_anchors": len(self.anchor_points),
            "is_finalized": self.is_finalized,
            "has_mask": self.mask is not None,
            "can_undo": len(self.anchor_points) > 0 and not self.is_finalized
        }
    
    def draw_preview(self, frame):
        """
        Draw lasso path and anchor points
        
        Args:
            frame: Frame to draw on
        """
        if self.is_finalized and self.mask is not None:
            # Draw filled polygon with transparency
            overlay = frame.copy()
            overlay[self.mask > 0] = self.color
            cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
            
            # Draw polygon outline
            if len(self.anchor_points) > 1:
                pts = np.array(self.anchor_points, dtype=np.int32)
                cv2.polylines(frame, [pts], True, self.color, self.thickness)
        
        elif len(self.anchor_points) > 0:
            # Draw path between anchors
            complete_path = self.anchor_points + self.current_path
            
            if len(complete_path) > 1:
                pts = np.array(complete_path, dtype=np.int32)
                cv2.polylines(frame, [pts], False, self.color, self.thickness)
            
            # Draw anchor points
            for anchor in self.anchor_points:
                cv2.circle(frame, anchor, self.anchor_radius, 
                          self.anchor_color, -1)
                cv2.circle(frame, anchor, self.anchor_radius + 1, 
                          self.color, 1)
            
            # Highlight first anchor
            if len(self.anchor_points) > 0:
                cv2.circle(frame, self.anchor_points[0], 
                          self.anchor_radius + 2, (0, 255, 0), 2)
            
            # Draw closure indicator if near first point
            if len(self.anchor_points) >= 3 and self.current_path:
                first_x, first_y = self.anchor_points[0]
                last_x, last_y = self.current_path[-1] if self.current_path else self.anchor_points[-1]
                distance = np.sqrt((last_x - first_x)**2 + (last_y - first_y)**2)
                
                if distance <= self.closure_threshold:
                    cv2.circle(frame, self.anchor_points[0], 
                             self.closure_threshold, (0, 255, 0), 1)
    
    def adjust_edge_strength(self, strength):
        """
        Adjust edge detection strength
        
        Args:
            strength: 0.0 (weak) to 1.0 (strong)
        """
        self.edge_detector.adjust_edge_strength(strength)
        
        # Reprocess image
        edge_data = self.edge_detector.process_image(self.image)
        self.cost_map = edge_data["cost_map"]
        
        # Update scissors
        self.scissors.update_cost_map(self.cost_map)
    
    def get_edge_visualization(self):
        """Get visualization of detected edges"""
        return self.edge_detector.visualize_edges(self.image)
