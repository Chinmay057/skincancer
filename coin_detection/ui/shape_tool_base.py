"""
Shape Tool Base - Abstract base class for all shape tools
Defines the interface that all shape tools must implement
"""

from abc import ABC, abstractmethod
import numpy as np


class ShapeToolBase(ABC):
    """Abstract base class for shape tools"""
    
    def __init__(self, image):
        """
        Initialize shape tool
        
        Args:
            image: Captured image to annotate (BGR)
        """
        self.image = image
        self.height, self.width = image.shape[:2]
        self.is_finalized = False
        self.mask = None
    
    @abstractmethod
    def add_point(self, x, y):
        """
        Add a point to the shape (e.g., click event)
        
        Args:
            x, y: Point coordinates
            
        Returns:
            bool: True if point was added successfully
        """
        pass
    
    @abstractmethod
    def update_preview(self, x, y):
        """
        Update live preview as cursor moves
        
        Args:
            x, y: Current cursor position
        """
        pass
    
    @abstractmethod
    def finalize_shape(self):
        """
        Complete the shape and generate mask
        
        Returns:
            bool: True if shape was finalized successfully
        """
        pass
    
    @abstractmethod
    def reset(self):
        """Clear current shape and start over"""
        pass
    
    def get_mask(self):
        """
        Get the binary mask of the shape
        
        Returns:
            numpy.ndarray: Binary mask (uint8) or None if not finalized
        """
        return self.mask
    
    @abstractmethod
    def get_state(self):
        """
        Get current state information
        
        Returns:
            dict: State information (tool-specific)
        """
        pass
    
    @abstractmethod
    def draw_preview(self, frame):
        """
        Draw the shape preview on frame
        
        Args:
            frame: Frame to draw on (will be modified in-place)
        """
        pass
    
    def is_complete(self):
        """
        Check if shape is complete and finalized
        
        Returns:
            bool: True if shape is finalized
        """
        return self.is_finalized
    
    def _create_mask_from_contour(self, contour):
        """
        Helper method to create mask from contour points
        
        Args:
            contour: List of (x, y) points or numpy array
            
        Returns:
            numpy.ndarray: Binary mask
        """
        mask = np.zeros((self.height, self.width), dtype=np.uint8)
        
        if len(contour) > 0:
            # Convert to numpy array if needed
            if isinstance(contour, list):
                contour = np.array(contour, dtype=np.int32)
            
            # Fill polygon
            import cv2
            cv2.fillPoly(mask, [contour], 255)
        
        return mask
    
    def get_tool_name(self):
        """
        Get the name of this tool
        
        Returns:
            str: Tool name
        """
        return self.__class__.__name__.replace('Tool', '')
