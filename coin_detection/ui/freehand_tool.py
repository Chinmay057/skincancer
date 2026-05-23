"""
Freehand Tool - Draw freeform lesion outlines
Click and drag to draw, automatically closes when mouse released
"""

import cv2
import numpy as np
from ui.shape_tool_base import ShapeToolBase


class FreehandTool(ShapeToolBase):
    """Freehand drawing tool"""
    
    def __init__(self, image):
        super().__init__(image)
        self.path_points = []
        self.is_drawing = False
        self.smoothing_enabled = True
        self.smoothing_window = 5  # Points to average for smoothing
        
        # Visual settings
        self.color = (128, 0, 255)  # Purple
        self.thickness = 2
    
    def add_point(self, x, y):
        """
        Start or stop drawing (mouse down/up)
        
        Args:
            x, y: Point coordinates
            
        Returns:
            bool: True if action was performed
        """
        if self.is_finalized:
            return False
        
        if not self.is_drawing:
            # Start drawing
            self.is_drawing = True
            self.path_points = [(x, y)]
            return True
        else:
            # Stop drawing and finalize
            if len(self.path_points) > 2:
                self.finalize_shape()
            return True
    
    def update_preview(self, x, y):
        """
        Add point to path while drawing
        
        Args:
            x, y: Current cursor position
        """
        if self.is_drawing:
            # Add point to path
            self.path_points.append((x, y))
            
            # Optional: Limit path length to prevent memory issues
            if len(self.path_points) > 10000:
                # Simplify path by removing every other point
                self.path_points = self.path_points[::2]
    
    def finalize_shape(self):
        """
        Complete the freehand shape and generate mask
        
        Returns:
            bool: True if successful
        """
        if len(self.path_points) < 3:
            return False
        
        # Smooth the path if enabled
        if self.smoothing_enabled:
            smoothed_points = self._smooth_path(self.path_points)
        else:
            smoothed_points = self.path_points
        
        # Simplify path to reduce points (Douglas-Peucker algorithm)
        simplified_points = self._simplify_path(smoothed_points, epsilon=2.0)
        
        # Create mask from path
        self.mask = self._create_mask_from_contour(simplified_points)
        
        self.is_finalized = True
        self.is_drawing = False
        self.path_points = simplified_points  # Store simplified version
        
        return True
    
    def reset(self):
        """Clear current freehand path"""
        self.path_points = []
        self.is_drawing = False
        self.is_finalized = False
        self.mask = None
    
    def get_state(self):
        """
        Get current state
        
        Returns:
            dict: State information
        """
        return {
            "tool_name": "Freehand",
            "is_drawing": self.is_drawing,
            "is_finalized": self.is_finalized,
            "num_points": len(self.path_points),
            "has_mask": self.mask is not None
        }
    
    def draw_preview(self, frame):
        """
        Draw freehand path preview
        
        Args:
            frame: Frame to draw on
        """
        if len(self.path_points) > 1:
            pts = np.array(self.path_points, dtype=np.int32)
            
            if self.is_finalized and self.mask is not None:
                # Draw filled shape with transparency
                overlay = frame.copy()
                overlay[self.mask > 0] = self.color
                cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
                
                # Draw closed outline
                cv2.polylines(frame, [pts], True, self.color, self.thickness)
            else:
                # Draw open path
                cv2.polylines(frame, [pts], False, self.color, self.thickness)
                
                # Draw start point indicator
                if len(self.path_points) > 0:
                    cv2.circle(frame, self.path_points[0], 6, (0, 255, 0), -1)
                    cv2.circle(frame, self.path_points[0], 7, self.color, 1)
    
    def _smooth_path(self, points):
        """
        Smooth path using moving average
        
        Args:
            points: List of (x, y) points
            
        Returns:
            list: Smoothed points
        """
        if len(points) < self.smoothing_window:
            return points
        
        smoothed = []
        half_window = self.smoothing_window // 2
        
        for i in range(len(points)):
            start_idx = max(0, i - half_window)
            end_idx = min(len(points), i + half_window + 1)
            
            window_points = points[start_idx:end_idx]
            avg_x = sum(p[0] for p in window_points) / len(window_points)
            avg_y = sum(p[1] for p in window_points) / len(window_points)
            
            smoothed.append((int(avg_x), int(avg_y)))
        
        return smoothed
    
    def _simplify_path(self, points, epsilon=2.0):
        """
        Simplify path using Ramer-Douglas-Peucker algorithm
        
        Args:
            points: List of (x, y) points
            epsilon: Simplification tolerance
            
        Returns:
            list: Simplified points
        """
        if len(points) < 3:
            return points
        
        # Convert to numpy array
        pts = np.array(points, dtype=np.float32)
        
        # Use OpenCV's approxPolyDP
        # First create a closed contour
        pts = pts.reshape((-1, 1, 2))
        simplified = cv2.approxPolyDP(pts, epsilon, closed=True)
        
        # Convert back to list of tuples
        result = [(int(p[0][0]), int(p[0][1])) for p in simplified]
        
        return result
