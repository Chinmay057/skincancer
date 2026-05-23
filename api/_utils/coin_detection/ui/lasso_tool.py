"""
Lasso Tool - Magnetic lasso for precise lesion boundary tracing
Uses intelligent scissors algorithm for edge-snapping
"""

import cv2
import numpy as np
from vision.edge_detector import EdgeDetector
from vision.intelligent_scissors import IntelligentScissors
from measurement.polygon_processor import PolygonProcessor


class LassoTool:
    def __init__(self, image, edge_strength=0.5):
        """
        Initialize lasso tool
        
        Args:
            image: Captured image to annotate (BGR)
            edge_strength: Edge detection strength (0.0-1.0)
        """
        self.image = image
        self.height, self.width = image.shape[:2]
        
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
        self.is_closed = False
        self.polygon_mask = None
        
        # Undo stack
        self.undo_stack = []
        self.max_undo = 50
    
    def add_anchor_point(self, x, y, snap_to_edge=True):
        """
        Add an anchor point to the lasso path
        
        Args:
            x, y: Point coordinates
            snap_to_edge: If True, snap to nearest edge
        
        Returns:
            tuple: Actual (x, y) added (after snapping)
        """
        if self.is_closed:
            return None
        
        # Snap to edge if enabled
        if snap_to_edge and self.anchor_points:
            x, y = self.scissors.get_snap_point(x, y, search_radius=10)
        
        # Check if close to first point (auto-close)
        if len(self.anchor_points) >= 3:
            first_x, first_y = self.anchor_points[0]
            distance = np.sqrt((x - first_x)**2 + (y - first_y)**2)
            
            if distance <= self.polygon_processor.closure_threshold:
                # Close the polygon
                self.close_polygon()
                return (first_x, first_y)
        
        # Add to anchor points
        self.anchor_points.append((x, y))
        
        # Save to undo stack
        self._save_to_undo()
        
        return (x, y)
    
    def update_live_path(self, cursor_x, cursor_y):
        """
        Update the live-wire path from last anchor to cursor
        
        Args:
            cursor_x, cursor_y: Current cursor position
        """
        if self.is_closed or not self.anchor_points:
            self.current_path = []
            return
        
        # Simple straight line from last anchor to cursor for real-time performance
        last_x, last_y = self.anchor_points[-1]
        
        # Use Bresenham's line algorithm via OpenCV
        temp_img = np.zeros((self.height, self.width), dtype=np.uint8)
        cv2.line(temp_img, (int(last_x), int(last_y)), (int(cursor_x), int(cursor_y)), 255, 1)
        
        # Extract points along the line
        points = np.column_stack(np.where(temp_img > 0))
        if len(points) > 0:
            # Convert to (x, y) format
            self.current_path = [(int(p[1]), int(p[0])) for p in points]
        else:
            self.current_path = [(int(cursor_x), int(cursor_y))]
    
    def close_polygon(self):
        """Close the polygon and generate mask"""
        if len(self.anchor_points) < 3:
            return False
        
        # Close polygon
        closed_points = self.polygon_processor.close_polygon(self.anchor_points)
        
        # Validate
        validation = self.polygon_processor.validate_polygon(closed_points)
        
        if not validation["valid"]:
            return False
        
        # Generate mask
        self.polygon_mask = self.polygon_processor.create_mask(
            closed_points, (self.height, self.width)
        )
        
        self.is_closed = True
        self.current_path = []
        
        return True
    
    def undo_last_point(self):
        """Remove the last anchor point"""
        if not self.anchor_points or self.is_closed:
            return False
        
        self.anchor_points.pop()
        self.current_path = []
        
        return True
    
    def _save_to_undo(self):
        """Save current state to undo stack"""
        state = {
            "anchor_points": self.anchor_points.copy(),
            "is_closed": self.is_closed
        }
        
        self.undo_stack.append(state)
        
        # Limit stack size
        if len(self.undo_stack) > self.max_undo:
            self.undo_stack.pop(0)
    
    def restore_from_undo(self):
        """Restore from undo stack"""
        if not self.undo_stack:
            return False
        
        state = self.undo_stack.pop()
        self.anchor_points = state["anchor_points"]
        self.is_closed = state["is_closed"]
        self.current_path = []
        
        return True
    
    def get_complete_path(self):
        """
        Get complete path including all anchor points and segments
        
        Returns:
            list: All points in the path
        """
        if not self.anchor_points:
            return []
        
        if self.is_closed:
            # Return closed polygon
            return self.anchor_points + [self.anchor_points[0]]
        
        # Return anchor points as the path
        return self.anchor_points
    
    def get_mask(self):
        """Get the polygon mask (only available after closing)"""
        return self.polygon_mask
    
    def reset(self):
        """Reset the lasso tool"""
        self.anchor_points = []
        self.current_path = []
        self.is_closed = False
        self.polygon_mask = None
        self.undo_stack = []
    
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
    
    def get_state(self):
        """Get current state information"""
        return {
            "num_anchors": len(self.anchor_points),
            "is_closed": self.is_closed,
            "has_mask": self.polygon_mask is not None,
            "can_undo": len(self.anchor_points) > 0 and not self.is_closed
        }
