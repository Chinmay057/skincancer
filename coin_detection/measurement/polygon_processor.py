"""
Polygon Processor - Handles polygon validation, closure, and mask generation
"""

import cv2
import numpy as np


class PolygonProcessor:
    def __init__(self, closure_threshold=15, min_area_pixels=100):
        """
        Initialize polygon processor
        
        Args:
            closure_threshold: Maximum distance for polygon closure (pixels)
            min_area_pixels: Minimum polygon area to be valid
        """
        self.closure_threshold = closure_threshold
        self.min_area_pixels = min_area_pixels
    
    def is_closed(self, points):
        """
        Check if polygon is closed (first and last points are close)
        
        Args:
            points: List of (x, y) points
        
        Returns:
            bool: True if closed
        """
        if len(points) < 3:
            return False
        
        first = np.array(points[0])
        last = np.array(points[-1])
        
        distance = np.linalg.norm(first - last)
        
        return distance <= self.closure_threshold
    
    def close_polygon(self, points):
        """
        Close polygon by adding first point at the end if needed
        
        Args:
            points: List of (x, y) points
        
        Returns:
            list: Closed polygon points
        """
        if not points:
            return []
        
        if not self.is_closed(points):
            points = points + [points[0]]
        
        return points
    
    def validate_polygon(self, points):
        """
        Validate polygon meets minimum requirements
        
        Args:
            points: List of (x, y) points
        
        Returns:
            dict: Validation result
                {
                    "valid": bool,
                    "errors": list of error messages,
                    "warnings": list of warning messages
                }
        """
        errors = []
        warnings = []
        
        # Check minimum points
        if len(points) < 3:
            errors.append("Polygon must have at least 3 points")
            return {"valid": False, "errors": errors, "warnings": warnings}
        
        # Check if closed
        if not self.is_closed(points):
            warnings.append("Polygon not closed - will auto-close")
        
        # Check area
        area = self.calculate_area(points)
        if area < self.min_area_pixels:
            errors.append(f"Polygon area too small ({area:.0f} < {self.min_area_pixels} pixels)")
        
        # Check for self-intersection (simple check)
        if self._has_self_intersection(points):
            warnings.append("Polygon may have self-intersections")
        
        valid = len(errors) == 0
        return {"valid": valid, "errors": errors, "warnings": warnings}
    
    def _has_self_intersection(self, points):
        """
        Simple check for self-intersecting polygon
        
        Args:
            points: List of (x, y) points
        
        Returns:
            bool: True if likely self-intersecting
        """
        # This is a simplified check - full intersection detection is complex
        # For now, just check if polygon area is suspiciously small
        if len(points) < 4:
            return False
        
        area = self.calculate_area(points)
        perimeter = self.calculate_perimeter(points)
        
        # If perimeter is very large but area is small, likely self-intersecting
        if perimeter > 0:
            compactness = (4 * np.pi * area) / (perimeter ** 2)
            return compactness < 0.01
        
        return False
    
    def calculate_area(self, points):
        """
        Calculate polygon area using Shoelace formula
        
        Args:
            points: List of (x, y) points
        
        Returns:
            float: Area in pixels
        """
        if len(points) < 3:
            return 0.0
        
        # Convert to numpy array
        pts = np.array(points, dtype=np.float32)
        
        # Use OpenCV contourArea
        area = cv2.contourArea(pts)
        
        return abs(area)
    
    def calculate_perimeter(self, points):
        """
        Calculate polygon perimeter
        
        Args:
            points: List of (x, y) points
        
        Returns:
            float: Perimeter in pixels
        """
        if len(points) < 2:
            return 0.0
        
        # Convert to numpy array
        pts = np.array(points, dtype=np.float32)
        
        # Use OpenCV arcLength
        perimeter = cv2.arcLength(pts, closed=True)
        
        return perimeter
    
    def create_mask(self, points, image_shape):
        """
        Create binary mask from polygon
        
        Args:
            points: List of (x, y) points
            image_shape: (height, width) of output mask
        
        Returns:
            numpy.ndarray: Binary mask (uint8)
        """
        height, width = image_shape
        mask = np.zeros((height, width), dtype=np.uint8)
        
        if len(points) < 3:
            return mask
        
        # Convert points to numpy array
        pts = np.array(points, dtype=np.int32)
        
        # Fill polygon
        cv2.fillPoly(mask, [pts], 255)
        
        return mask
    
    def refine_mask(self, mask, kernel_size=3):
        """
        Refine mask using morphological operations
        
        Args:
            mask: Binary mask
            kernel_size: Kernel size for morphological operations
        
        Returns:
            numpy.ndarray: Refined mask
        """
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        
        # Close small holes
        refined = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Remove small noise
        refined = cv2.morphologyEx(refined, cv2.MORPH_OPEN, kernel)
        
        return refined
    
    def simplify_polygon(self, points, epsilon_factor=0.01):
        """
        Simplify polygon using Douglas-Peucker algorithm
        
        Args:
            points: List of (x, y) points
            epsilon_factor: Simplification factor (0-1)
        
        Returns:
            list: Simplified points
        """
        if len(points) < 3:
            return points
        
        # Convert to numpy array
        pts = np.array(points, dtype=np.float32)
        
        # Calculate epsilon based on perimeter
        perimeter = cv2.arcLength(pts, closed=True)
        epsilon = epsilon_factor * perimeter
        
        # Simplify
        simplified = cv2.approxPolyDP(pts, epsilon, closed=True)
        
        # Convert back to list of tuples
        return [(int(p[0][0]), int(p[0][1])) for p in simplified]
    
    def get_bounding_box(self, points):
        """
        Get bounding box of polygon
        
        Args:
            points: List of (x, y) points
        
        Returns:
            tuple: (x, y, width, height)
        """
        if not points:
            return (0, 0, 0, 0)
        
        pts = np.array(points)
        x, y, w, h = cv2.boundingRect(pts.astype(np.int32))
        
        return (x, y, w, h)
    
    def get_contour_from_mask(self, mask):
        """
        Extract contour from binary mask
        
        Args:
            mask: Binary mask
        
        Returns:
            numpy.ndarray: Contour points
        """
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        
        if not contours:
            return np.array([])
        
        # Return largest contour
        largest = max(contours, key=cv2.contourArea)
        
        return largest
