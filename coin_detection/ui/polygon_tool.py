"""
Polygon Tool - Draw polygonal lesion outlines
Click to add vertices, double-click or click near start to close
"""

import cv2
import numpy as np
from ui.shape_tool_base import ShapeToolBase


class PolygonTool(ShapeToolBase):
    """Polygon drawing tool with straight edges"""
    
    def __init__(self, image):
        super().__init__(image)
        self.vertices = []
        self.current_point = None
        self.closure_threshold = 15  # pixels
        
        # Visual settings
        self.color = (0, 255, 255)  # Yellow
        self.vertex_color = (255, 255, 255)  # White
        self.thickness = 2
        self.vertex_radius = 5
    
    def add_point(self, x, y):
        """
        Add a vertex to the polygon
        
        Args:
            x, y: Point coordinates
            
        Returns:
            bool: True if point was added
        """
        if self.is_finalized:
            return False
        
        # Check if close to first point (auto-close)
        if len(self.vertices) >= 3:
            first_x, first_y = self.vertices[0]
            distance = np.sqrt((x - first_x)**2 + (y - first_y)**2)
            
            if distance <= self.closure_threshold:
                # Close the polygon
                self.finalize_shape()
                return True
        
        # Add vertex
        self.vertices.append((x, y))
        return True
    
    def update_preview(self, x, y):
        """
        Update preview line from last vertex to cursor
        
        Args:
            x, y: Current cursor position
        """
        self.current_point = (x, y)
    
    def finalize_shape(self):
        """
        Complete the polygon and generate mask
        
        Returns:
            bool: True if successful
        """
        if len(self.vertices) < 3:
            return False
        
        # Create mask from vertices
        self.mask = self._create_mask_from_contour(self.vertices)
        
        self.is_finalized = True
        self.current_point = None
        
        return True
    
    def reset(self):
        """Clear current polygon"""
        self.vertices = []
        self.current_point = None
        self.is_finalized = False
        self.mask = None
    
    def undo_last_vertex(self):
        """
        Remove the last vertex
        
        Returns:
            bool: True if a vertex was removed
        """
        if self.vertices and not self.is_finalized:
            self.vertices.pop()
            return True
        return False
    
    def get_state(self):
        """
        Get current state
        
        Returns:
            dict: State information
        """
        return {
            "tool_name": "Polygon",
            "num_vertices": len(self.vertices),
            "is_finalized": self.is_finalized,
            "has_mask": self.mask is not None,
            "can_undo": len(self.vertices) > 0 and not self.is_finalized
        }
    
    def draw_preview(self, frame):
        """
        Draw polygon preview
        
        Args:
            frame: Frame to draw on
        """
        if self.is_finalized and self.mask is not None:
            # Draw filled polygon with transparency
            overlay = frame.copy()
            overlay[self.mask > 0] = self.color
            cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
            
            # Draw polygon outline
            if len(self.vertices) > 1:
                pts = np.array(self.vertices, dtype=np.int32)
                cv2.polylines(frame, [pts], True, self.color, self.thickness)
        
        elif len(self.vertices) > 0:
            # Draw edges between vertices
            if len(self.vertices) > 1:
                pts = np.array(self.vertices, dtype=np.int32)
                cv2.polylines(frame, [pts], False, self.color, self.thickness)
            
            # Draw line from last vertex to current cursor position
            if self.current_point:
                last_vertex = self.vertices[-1]
                cv2.line(frame, last_vertex, self.current_point, 
                        self.color, self.thickness)
                
                # Draw closure indicator if near first vertex
                if len(self.vertices) >= 3:
                    first_x, first_y = self.vertices[0]
                    curr_x, curr_y = self.current_point
                    distance = np.sqrt((curr_x - first_x)**2 + (curr_y - first_y)**2)
                    
                    if distance <= self.closure_threshold:
                        # Highlight first vertex
                        cv2.circle(frame, self.vertices[0], 
                                 self.closure_threshold, (0, 255, 0), 1)
            
            # Draw vertices
            for vertex in self.vertices:
                cv2.circle(frame, vertex, self.vertex_radius, 
                          self.vertex_color, -1)
                cv2.circle(frame, vertex, self.vertex_radius + 1, 
                          self.color, 1)
            
            # Highlight first vertex
            if len(self.vertices) > 0:
                cv2.circle(frame, self.vertices[0], self.vertex_radius + 2, 
                          (0, 255, 0), 2)
