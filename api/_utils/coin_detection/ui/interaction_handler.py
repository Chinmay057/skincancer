"""
Interaction Handler - Manages user interactions with the lesion box
Handles mouse events for dragging, resizing, and overlap prevention
"""

import cv2
from utils.geometry import (
    rect_circle_overlap, rect_circle_has_min_distance, point_in_rect, 
    get_corner_at_point, constrain_rect_to_bounds
)
from config import LESION_BOX_INITIAL, COIN_CIRCLE, INTERACTION, VALIDATION


class InteractionHandler:
    def __init__(self, frame_width, frame_height, coin_circle_x, coin_circle_y, coin_circle_r):
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        # Coin circle parameters (for distance constraint)
        self.coin_circle_x = coin_circle_x
        self.coin_circle_y = coin_circle_y
        self.coin_circle_r = coin_circle_r
        
        # Scale factor for mm to pixel conversion
        self.mm_per_pixel = None
        self.min_distance_mm = VALIDATION["min_coin_box_distance_mm"]
        
        # Lesion box state
        self.box_x = LESION_BOX_INITIAL["x"]
        self.box_y = LESION_BOX_INITIAL["y"]
        self.box_width = LESION_BOX_INITIAL["width"]
        self.box_height = LESION_BOX_INITIAL["height"]
        
        # Interaction state
        self.is_dragging = False
        self.is_resizing = False
        self.resize_corner = None
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.box_start_x = 0
        self.box_start_y = 0
        self.box_start_width = 0
        self.box_start_height = 0
        
    def mouse_callback(self, event, x, y, flags, param):
        """
        Handle mouse events for lesion box interaction
        
        Args:
            event: OpenCV mouse event type
            x, y: Mouse coordinates
            flags: Additional flags
            param: Optional parameters
        """
        if event == cv2.EVENT_LBUTTONDOWN:
            self._handle_mouse_down(x, y)
        
        elif event == cv2.EVENT_MOUSEMOVE:
            self._handle_mouse_move(x, y)
        
        elif event == cv2.EVENT_LBUTTONUP:
            self._handle_mouse_up(x, y)
    
    def _handle_mouse_down(self, x, y):
        """Handle left mouse button down event"""
        # Check if clicking on a corner (for resizing)
        corner = get_corner_at_point(
            x, y, self.box_x, self.box_y, self.box_width, self.box_height,
            threshold=INTERACTION["resize_handle_threshold"]
        )
        
        if corner:
            self.is_resizing = True
            self.resize_corner = corner
            self.drag_start_x = x
            self.drag_start_y = y
            self.box_start_x = self.box_x
            self.box_start_y = self.box_y
            self.box_start_width = self.box_width
            self.box_start_height = self.box_height
        
        # Check if clicking inside box (for dragging)
        elif point_in_rect(x, y, self.box_x, self.box_y, self.box_width, self.box_height):
            self.is_dragging = True
            self.drag_start_x = x
            self.drag_start_y = y
            self.box_start_x = self.box_x
            self.box_start_y = self.box_y
    
    def _handle_mouse_move(self, x, y):
        """Handle mouse move event"""
        if self.is_resizing:
            self._resize_box(x, y)
        elif self.is_dragging:
            self._drag_box(x, y)
    
    def _handle_mouse_up(self, x, y):
        """Handle left mouse button up event"""
        self.is_dragging = False
        self.is_resizing = False
        self.resize_corner = None
    
    def _drag_box(self, x, y):
        """Drag the lesion box to a new position"""
        # Calculate new position
        dx = x - self.drag_start_x
        dy = y - self.drag_start_y
        
        new_x = self.box_start_x + dx
        new_y = self.box_start_y + dy
        
        # Check for minimum distance constraint with coin circle
        if INTERACTION["overlap_check_enabled"]:
            if not rect_circle_has_min_distance(
                new_x, new_y, self.box_width, self.box_height,
                self.coin_circle_x, self.coin_circle_y, self.coin_circle_r,
                self.min_distance_mm, self.mm_per_pixel
            ):
                return  # Block movement if minimum distance violated
        
        # Constrain to frame bounds
        new_x, new_y, _, _ = constrain_rect_to_bounds(
            new_x, new_y, self.box_width, self.box_height,
            self.frame_width, self.frame_height,
            min_size=LESION_BOX_INITIAL["min_size"]
        )
        
        self.box_x = new_x
        self.box_y = new_y
    
    def _resize_box(self, x, y):
        """Resize the lesion box from a corner"""
        dx = x - self.drag_start_x
        dy = y - self.drag_start_y
        
        new_x = self.box_start_x
        new_y = self.box_start_y
        new_width = self.box_start_width
        new_height = self.box_start_height
        
        # Adjust based on which corner is being dragged
        if self.resize_corner == 'tl':  # Top-left
            new_x = self.box_start_x + dx
            new_y = self.box_start_y + dy
            new_width = self.box_start_width - dx
            new_height = self.box_start_height - dy
        
        elif self.resize_corner == 'tr':  # Top-right
            new_y = self.box_start_y + dy
            new_width = self.box_start_width + dx
            new_height = self.box_start_height - dy
        
        elif self.resize_corner == 'br':  # Bottom-right
            new_width = self.box_start_width + dx
            new_height = self.box_start_height + dy
        
        elif self.resize_corner == 'bl':  # Bottom-left
            new_x = self.box_start_x + dx
            new_width = self.box_start_width - dx
            new_height = self.box_start_height + dy
        
        # Ensure minimum size
        min_size = LESION_BOX_INITIAL["min_size"]
        if new_width < min_size or new_height < min_size:
            return
        
        # Check for minimum distance constraint with coin circle
        if INTERACTION["overlap_check_enabled"]:
            if not rect_circle_has_min_distance(
                new_x, new_y, new_width, new_height,
                self.coin_circle_x, self.coin_circle_y, self.coin_circle_r,
                self.min_distance_mm, self.mm_per_pixel
            ):
                return  # Block resize if minimum distance violated
        
        # Constrain to frame bounds
        new_x, new_y, new_width, new_height = constrain_rect_to_bounds(
            new_x, new_y, new_width, new_height,
            self.frame_width, self.frame_height,
            min_size=min_size
        )
        
        self.box_x = new_x
        self.box_y = new_y
        self.box_width = new_width
        self.box_height = new_height
    
    def get_box_params(self):
        """
        Get current lesion box parameters
        
        Returns:
            tuple: (x, y, width, height)
        """
        return self.box_x, self.box_y, self.box_width, self.box_height
    
    def is_overlapping(self):
        """
        Check if lesion box is violating the minimum distance constraint with coin circle
        
        Returns:
            bool: True if violating distance constraint (too close or overlapping)
        """
        return not rect_circle_has_min_distance(
            self.box_x, self.box_y, self.box_width, self.box_height,
            self.coin_circle_x, self.coin_circle_y, self.coin_circle_r,
            self.min_distance_mm, self.mm_per_pixel
        )
    
    def update_scale_factor(self, mm_per_pixel):
        """
        Update the mm per pixel scale factor for distance calculations
        
        Args:
            mm_per_pixel: Scale factor (mm per pixel)
        """
        self.mm_per_pixel = mm_per_pixel
    
    def reset_box(self):
        """Reset lesion box to initial position and size"""
        self.box_x = LESION_BOX_INITIAL["x"]
        self.box_y = LESION_BOX_INITIAL["y"]
        self.box_width = LESION_BOX_INITIAL["width"]
        self.box_height = LESION_BOX_INITIAL["height"]
