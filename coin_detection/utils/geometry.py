"""
Geometry utility functions for the Coin-Guided Lesion Measurement System
Handles rectangle-circle intersections, bounding boxes, and shape analysis
"""

import numpy as np
import math


def rect_circle_overlap(rect_x, rect_y, rect_w, rect_h, circle_x, circle_y, circle_r):
    """
    Check if a rectangle overlaps with a circle
    
    Args:
        rect_x, rect_y: Top-left corner of rectangle
        rect_w, rect_h: Width and height of rectangle
        circle_x, circle_y: Center of circle
        circle_r: Radius of circle
    
    Returns:
        bool: True if rectangle and circle overlap
    """
    # Find the closest point on the rectangle to the circle center
    closest_x = max(rect_x, min(circle_x, rect_x + rect_w))
    closest_y = max(rect_y, min(circle_y, rect_y + rect_h))
    
    # Calculate distance from circle center to closest point
    distance = math.sqrt((closest_x - circle_x)**2 + (closest_y - circle_y)**2)
    
    # Check if distance is less than radius
    return distance < circle_r


def rect_circle_min_distance(rect_x, rect_y, rect_w, rect_h, circle_x, circle_y, circle_r):
    """
    Calculate the minimum distance between a rectangle's edge and a circle's edge
    
    Args:
        rect_x, rect_y: Top-left corner of rectangle
        rect_w, rect_h: Width and height of rectangle
        circle_x, circle_y: Center of circle
        circle_r: Radius of circle
    
    Returns:
        float: Minimum distance in pixels (negative if overlapping)
    """
    # Find the closest point on the rectangle to the circle center
    closest_x = max(rect_x, min(circle_x, rect_x + rect_w))
    closest_y = max(rect_y, min(circle_y, rect_y + rect_h))
    
    # Calculate distance from circle center to closest point on rectangle
    distance_to_center = math.sqrt((closest_x - circle_x)**2 + (closest_y - circle_y)**2)
    
    # Minimum distance is the distance to center minus the radius
    # Negative means they overlap
    return distance_to_center - circle_r


def rect_circle_has_min_distance(rect_x, rect_y, rect_w, rect_h, circle_x, circle_y, circle_r, 
                                   min_distance_mm, mm_per_pixel):
    """
    Check if a rectangle maintains a minimum distance from a circle (in mm)
    
    Args:
        rect_x, rect_y: Top-left corner of rectangle
        rect_w, rect_h: Width and height of rectangle
        circle_x, circle_y: Center of circle
        circle_r: Radius of circle
        min_distance_mm: Minimum required distance in millimeters
        mm_per_pixel: Scale factor (mm per pixel)
    
    Returns:
        bool: True if rectangle maintains minimum distance from circle
    """
    if mm_per_pixel is None or mm_per_pixel <= 0:
        # If no scale factor, fall back to simple overlap check
        return not rect_circle_overlap(rect_x, rect_y, rect_w, rect_h, circle_x, circle_y, circle_r)
    
    # Calculate minimum distance in pixels
    min_distance_pixels = min_distance_mm / mm_per_pixel
    
    # Get actual distance between rectangle and circle edges
    actual_distance = rect_circle_min_distance(rect_x, rect_y, rect_w, rect_h, circle_x, circle_y, circle_r)
    
    # Check if actual distance meets minimum requirement
    return actual_distance >= min_distance_pixels



def point_in_rect(px, py, rect_x, rect_y, rect_w, rect_h):
    """
    Check if a point is inside a rectangle
    
    Args:
        px, py: Point coordinates
        rect_x, rect_y: Top-left corner of rectangle
        rect_w, rect_h: Width and height of rectangle
    
    Returns:
        bool: True if point is inside rectangle
    """
    return (rect_x <= px <= rect_x + rect_w and 
            rect_y <= py <= rect_y + rect_h)


def point_in_circle(px, py, circle_x, circle_y, circle_r):
    """
    Check if a point is inside a circle
    
    Args:
        px, py: Point coordinates
        circle_x, circle_y: Center of circle
        circle_r: Radius of circle
    
    Returns:
        bool: True if point is inside circle
    """
    distance = math.sqrt((px - circle_x)**2 + (py - circle_y)**2)
    return distance <= circle_r


def calculate_circularity(contour):
    """
    Calculate circularity of a contour (0 = line, 1 = perfect circle)
    
    Args:
        contour: OpenCV contour
    
    Returns:
        float: Circularity value between 0 and 1
    """
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    
    if perimeter == 0:
        return 0
    
    circularity = 4 * math.pi * area / (perimeter * perimeter)
    return min(circularity, 1.0)  # Cap at 1.0


def calculate_coverage(circle_x, circle_y, circle_r, ref_circle_x, ref_circle_y, ref_circle_r):
    """
    Calculate what percentage of a detected circle is inside a reference circle
    
    Args:
        circle_x, circle_y, circle_r: Detected circle parameters
        ref_circle_x, ref_circle_y, ref_circle_r: Reference circle parameters
    
    Returns:
        float: Coverage percentage (0.0 to 1.0)
    """
    # Calculate distance between centers
    center_distance = math.sqrt((circle_x - ref_circle_x)**2 + (circle_y - ref_circle_y)**2)
    
    # If detected circle is completely inside reference circle
    if center_distance + circle_r <= ref_circle_r:
        return 1.0
    
    # If circles don't overlap at all
    if center_distance >= circle_r + ref_circle_r:
        return 0.0
    
    # Partial overlap - approximate coverage
    # This is a simplified calculation
    overlap_ratio = (ref_circle_r - center_distance) / circle_r
    return max(0.0, min(1.0, overlap_ratio))


def get_rect_corners(rect_x, rect_y, rect_w, rect_h):
    """
    Get the four corners of a rectangle
    
    Args:
        rect_x, rect_y: Top-left corner
        rect_w, rect_h: Width and height
    
    Returns:
        list: List of (x, y) tuples for each corner
    """
    return [
        (rect_x, rect_y),  # Top-left
        (rect_x + rect_w, rect_y),  # Top-right
        (rect_x + rect_w, rect_y + rect_h),  # Bottom-right
        (rect_x, rect_y + rect_h)  # Bottom-left
    ]


def get_corner_at_point(px, py, rect_x, rect_y, rect_w, rect_h, threshold=15):
    """
    Determine which corner of a rectangle is closest to a point
    
    Args:
        px, py: Point coordinates
        rect_x, rect_y: Top-left corner of rectangle
        rect_w, rect_h: Width and height
        threshold: Maximum distance to consider a corner "hit"
    
    Returns:
        str or None: Corner identifier ('tl', 'tr', 'br', 'bl') or None
    """
    corners = {
        'tl': (rect_x, rect_y),
        'tr': (rect_x + rect_w, rect_y),
        'br': (rect_x + rect_w, rect_y + rect_h),
        'bl': (rect_x, rect_y + rect_h)
    }
    
    for corner_id, (cx, cy) in corners.items():
        distance = math.sqrt((px - cx)**2 + (py - cy)**2)
        if distance <= threshold:
            return corner_id
    
    return None


def constrain_rect_to_bounds(rect_x, rect_y, rect_w, rect_h, max_width, max_height, min_size=50):
    """
    Constrain a rectangle to stay within bounds and maintain minimum size
    
    Args:
        rect_x, rect_y: Top-left corner
        rect_w, rect_h: Width and height
        max_width, max_height: Maximum bounds
        min_size: Minimum width/height
    
    Returns:
        tuple: (x, y, w, h) constrained values
    """
    # Ensure minimum size
    rect_w = max(rect_w, min_size)
    rect_h = max(rect_h, min_size)
    
    # Constrain to bounds
    rect_x = max(0, min(rect_x, max_width - rect_w))
    rect_y = max(0, min(rect_y, max_height - rect_h))
    
    # Ensure rectangle doesn't exceed bounds
    if rect_x + rect_w > max_width:
        rect_w = max_width - rect_x
    if rect_y + rect_h > max_height:
        rect_h = max_height - rect_y
    
    return rect_x, rect_y, rect_w, rect_h


# Import cv2 for contour operations
try:
    import cv2
except ImportError:
    # If cv2 not available, circularity function won't work
    pass
