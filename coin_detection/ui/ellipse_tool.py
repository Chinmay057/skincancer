"""
Ellipse Tool - Draw elliptical/circular lesion outlines
Click and drag to define bounding box, ellipse fits within
"""

import cv2
import numpy as np
from ui.shape_tool_base import ShapeToolBase


class EllipseTool(ShapeToolBase):
    """Ellipse drawing tool"""
    
    def __init__(self, image):
        super().__init__(image)
        self.start_point = None
        self.end_point = None
        self.is_drawing = False
        
        # Visual settings
        self.color = (255, 128, 0)  # Orange
        self.thickness = 2
    
    def add_point(self, x, y):
        """
        Add a point (start or end of bounding box)
        
        Args:
            x, y: Point coordinates
            
        Returns:
            bool: True if point was added
        """
        if self.is_finalized:
            return False
        
        if not self.is_drawing:
            # Start drawing
            self.start_point = (x, y)
            self.end_point = (x, y)
            self.is_drawing = True
            return True
        else:
            # Finish drawing
            self.end_point = (x, y)
            self.finalize_shape()
            return True
    
    def update_preview(self, x, y):
        """
        Update ellipse preview as cursor moves
        
        Args:
            x, y: Current cursor position
        """
        if self.is_drawing and self.start_point:
            self.end_point = (x, y)
    
    def finalize_shape(self):
        """
        Complete the ellipse and generate mask
        
        Returns:
            bool: True if successful
        """
        if not self.start_point or not self.end_point:
            return False
        
        # Calculate ellipse parameters
        x1, y1 = self.start_point
        x2, y2 = self.end_point
        
        # Center point
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        
        # Axes lengths (semi-major and semi-minor)
        axis_x = abs(x2 - x1) // 2
        axis_y = abs(y2 - y1) // 2
        
        # Check minimum size
        if axis_x < 5 or axis_y < 5:
            return False
        
        # Create mask
        self.mask = np.zeros((self.height, self.width), dtype=np.uint8)
        cv2.ellipse(self.mask, (center_x, center_y), (axis_x, axis_y), 
                   0, 0, 360, 255, -1)
        
        self.is_finalized = True
        self.is_drawing = False
        
        return True
    
    def reset(self):
        """Clear current ellipse"""
        self.start_point = None
        self.end_point = None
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
            "tool_name": "Ellipse",
            "is_drawing": self.is_drawing,
            "is_finalized": self.is_finalized,
            "has_start": self.start_point is not None,
            "has_mask": self.mask is not None
        }
    
    def draw_preview(self, frame):
        """
        Draw ellipse preview
        
        Args:
            frame: Frame to draw on
        """
        if self.start_point and self.end_point:
            x1, y1 = self.start_point
            x2, y2 = self.end_point
            
            # Calculate ellipse parameters
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            axis_x = abs(x2 - x1) // 2
            axis_y = abs(y2 - y1) // 2
            
            if axis_x > 0 and axis_y > 0:
                if self.is_finalized and self.mask is not None:
                    # Draw filled ellipse with transparency
                    overlay = frame.copy()
                    overlay[self.mask > 0] = self.color
                    cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
                
                # Draw ellipse outline
                cv2.ellipse(frame, (center_x, center_y), (axis_x, axis_y),
                           0, 0, 360, self.color, self.thickness)
                
                if self.is_drawing:
                    # Draw bounding box in preview mode
                    x_min = min(x1, x2)
                    x_max = max(x1, x2)
                    y_min = min(y1, y2)
                    y_max = max(y1, y2)
                    cv2.rectangle(frame, (x_min, y_min), (x_max, y_max),
                                (128, 128, 128), 1)
                    
                    # Draw corner handles
                    for point in [(x1, y1), (x2, y1), (x1, y2), (x2, y2)]:
                        cv2.circle(frame, point, 4, (255, 255, 255), -1)
                        cv2.circle(frame, point, 5, self.color, 1)
