"""
ABCD Visualizer - Creates geometric visualizations for ABCD analysis
Generates visual overlays showing asymmetry, border, color, and diameter analysis
"""

import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image


def normalize_to_percentage(metric_name, raw_value):
    """
    Convert raw ABCD metric values to percentage scores (0-100%)
    
    Args:
        metric_name: 'asymmetry', 'border', 'color', or 'diameter'
        raw_value: Raw metric value
        
    Returns:
        float: Percentage score (0-100)
    """
    if metric_name == 'asymmetry':
        # Asymmetry index is 0-1 scale
        # 0 = perfect symmetry (0%), 1 = complete asymmetry (100%)
        return min(100.0, raw_value * 100.0)
    
    elif metric_name == 'border':
        # Border irregularity: Compactness ratio
        # Circle = 1.0 (0%), highly irregular > 2.0 (100%)
        # Normalize: (value - 1.0) / 1.0 * 100, capped at 100
        normalized = ((raw_value - 1.0) / 1.0) * 100.0
        return min(100.0, max(0.0, normalized))
    
    elif metric_name == 'color':
        # Color variation: Standard deviation (typically 0-60 range)
        # Normalize to 0-100% scale
        # Assume 60 std dev = 100%
        normalized = (raw_value / 60.0) * 100.0
        return min(100.0, max(0.0, normalized))
    
    elif metric_name == 'diameter':
        # Diameter in mm
        # Medical threshold: 6mm is suspicious
        # Scale: 0mm = 0%, 6mm = 50%, 12mm = 100%
        if raw_value <= 6.0:
            return (raw_value / 6.0) * 50.0
        else:
            # Above 6mm, scale to 50-100%
            return 50.0 + min(50.0, ((raw_value - 6.0) / 6.0) * 50.0)
    
    return 0.0


def visualize_asymmetry(mask, original_image, horizontal_asymmetry, vertical_asymmetry):
    """
    Visualize asymmetry analysis with colored overlays showing symmetry axes
    
    Args:
        mask: Binary mask of lesion (uint8)
        original_image: Original BGR image
        horizontal_asymmetry: Left-right asymmetry score
        vertical_asymmetry: Top-bottom asymmetry score
        
    Returns:
        str: Base64 encoded image showing asymmetry visualization
    """
    # Resize mask to match original image if needed
    if mask.shape[:2] != original_image.shape[:2]:
        mask = cv2.resize(mask, (original_image.shape[1], original_image.shape[0]), 
                         interpolation=cv2.INTER_NEAREST)
    
    # Create visualization canvas
    vis = original_image.copy()
    
    # Find lesion contour
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    
    # Get largest contour
    contour = max(contours, key=cv2.contourArea)
    
    # Get bounding rectangle
    x, y, w, h = cv2.boundingRect(contour)
    
    # Calculate center
    center_x = x + w // 2
    center_y = y + h // 2
    
    # Draw vertical symmetry axis (for horizontal asymmetry)
    cv2.line(vis, (center_x, y), (center_x, y + h), (0, 255, 255), 2)
    
    # Draw horizontal symmetry axis (for vertical asymmetry)
    cv2.line(vis, (x, center_y), (x + w, center_y), (0, 255, 255), 2)
    
    # Create asymmetry heatmap overlay
    # Split mask into halves and compare
    h_img, w_img = mask.shape
    
    # Horizontal asymmetry overlay (left vs right)
    left_half = mask[:, :w_img//2]
    right_half = mask[:, w_img//2:]
    right_half_flipped = np.flip(right_half, axis=1)
    
    # Make same size
    min_width = min(left_half.shape[1], right_half_flipped.shape[1])
    left_half = left_half[:, :min_width]
    right_half_flipped = right_half_flipped[:, :min_width]
    
    # Calculate difference
    h_diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float))
    
    # Create colored overlay for horizontal asymmetry
    h_diff_normalized = (h_diff / 255.0 * 255).astype(np.uint8)
    h_diff_colored = cv2.applyColorMap(h_diff_normalized, cv2.COLORMAP_JET)
    
    # Blend with original (only on left half)
    overlay = vis.copy()
    overlay[:, :min_width] = cv2.addWeighted(
        vis[:, :min_width], 0.6,
        h_diff_colored[:h_img, :], 0.4,
        0
    )
    
    # Add labels
    cv2.putText(overlay, f"Horizontal Asymmetry: {horizontal_asymmetry:.2f}", 
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(overlay, f"Vertical Asymmetry: {vertical_asymmetry:.2f}", 
                (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Add axis labels
    cv2.putText(overlay, "Vertical Axis", (center_x + 5, y + 20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    cv2.putText(overlay, "Horizontal Axis", (x + 5, center_y - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    
    # Encode to base64
    _, buffer = cv2.imencode('.jpg', overlay)
    img_base64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')
    
    return img_base64


def visualize_diameter(mask, original_image, max_diameter_mm, min_diameter_mm, feret_points=None):
    """
    Visualize diameter measurements with annotated lines
    
    Args:
        mask: Binary mask of lesion (uint8)
        original_image: Original BGR image
        max_diameter_mm: Maximum diameter in mm
        min_diameter_mm: Minimum diameter in mm
        feret_points: Optional tuple of (point1, point2) for max diameter line
        
    Returns:
        str: Base64 encoded image showing diameter visualization
    """
    # Resize mask to match original image if needed
    if mask.shape[:2] != original_image.shape[:2]:
        mask = cv2.resize(mask, (original_image.shape[1], original_image.shape[0]), 
                         interpolation=cv2.INTER_NEAREST)
    
    # Create visualization canvas
    vis = original_image.copy()
    
    # Find lesion contour
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    
    # Get largest contour
    contour = max(contours, key=cv2.contourArea)
    
    # Draw contour
    cv2.drawContours(vis, [contour], -1, (0, 255, 0), 2)
    
    # If feret_points provided, use them; otherwise calculate
    if feret_points and len(feret_points) == 2:
        p1, p2 = feret_points
        p1 = tuple(map(int, p1))
        p2 = tuple(map(int, p2))
    else:
        # Calculate max diameter from contour
        points = contour.reshape(-1, 2)
        max_distance = 0
        p1, p2 = points[0], points[0]
        
        # Sample points for performance
        if len(points) > 100:
            step = len(points) // 50
            sample_points = points[::step]
        else:
            sample_points = points
        
        for i, pt1 in enumerate(sample_points):
            for pt2 in sample_points[i+1:]:
                dist = np.linalg.norm(pt1 - pt2)
                if dist > max_distance:
                    max_distance = dist
                    p1, p2 = tuple(map(int, pt1)), tuple(map(int, pt2))
    
    # Draw max diameter line
    cv2.line(vis, p1, p2, (0, 0, 255), 3)
    cv2.circle(vis, p1, 5, (0, 0, 255), -1)
    cv2.circle(vis, p2, 5, (0, 0, 255), -1)
    
    # Calculate midpoint for label
    mid_x = (p1[0] + p2[0]) // 2
    mid_y = (p1[1] + p2[1]) // 2
    
    # Draw max diameter label
    cv2.putText(vis, f"Max: {max_diameter_mm:.1f}mm", 
                (mid_x + 10, mid_y - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    # Draw min diameter (perpendicular to max)
    # Use rotated rectangle for min diameter
    rect = cv2.minAreaRect(contour)
    box = cv2.boxPoints(rect)
    box = np.int0(box)
    
    # Find the shorter side of the bounding box
    side1_len = np.linalg.norm(box[0] - box[1])
    side2_len = np.linalg.norm(box[1] - box[2])
    
    if side1_len < side2_len:
        min_p1, min_p2 = tuple(box[0]), tuple(box[1])
    else:
        min_p1, min_p2 = tuple(box[1]), tuple(box[2])
    
    # Draw min diameter line
    cv2.line(vis, min_p1, min_p2, (255, 0, 0), 2)
    
    # Min diameter label
    min_mid_x = (min_p1[0] + min_p2[0]) // 2
    min_mid_y = (min_p1[1] + min_p2[1]) // 2
    cv2.putText(vis, f"Min: {min_diameter_mm:.1f}mm", 
                (min_mid_x + 10, min_mid_y + 20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
    
    # Add legend
    cv2.putText(vis, "Diameter Measurements", 
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Encode to base64
    _, buffer = cv2.imencode('.jpg', vis)
    img_base64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')
    
    return img_base64


def create_abcd_composite(mask, original_image, metrics, feret_points=None):
    """
    Create a composite visualization showing all ABCD parameters
    
    Args:
        mask: Binary mask of lesion (uint8)
        original_image: Original BGR image
        metrics: Dictionary of ABCD metrics
        feret_points: Optional feret diameter points
        
    Returns:
        str: Base64 encoded composite image
    """
    # Resize mask to match original image if needed
    if mask.shape[:2] != original_image.shape[:2]:
        mask = cv2.resize(mask, (original_image.shape[1], original_image.shape[0]), 
                         interpolation=cv2.INTER_NEAREST)
    
    # Create visualization canvas
    vis = original_image.copy()
    
    # Find lesion contour
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    
    # Get largest contour
    contour = max(contours, key=cv2.contourArea)
    
    # Draw contour with color based on border irregularity
    border_score = metrics.get('border_irregularity', 1.0)
    if border_score > 1.5:
        border_color = (0, 0, 255)  # Red - irregular
    elif border_score > 1.2:
        border_color = (0, 165, 255)  # Orange - moderate
    else:
        border_color = (0, 255, 0)  # Green - regular
    
    cv2.drawContours(vis, [contour], -1, border_color, 3)
    
    # Get bounding rectangle for axes
    x, y, w, h = cv2.boundingRect(contour)
    center_x = x + w // 2
    center_y = y + h // 2
    
    # Draw symmetry axes
    cv2.line(vis, (center_x, y), (center_x, y + h), (255, 255, 0), 2, cv2.LINE_AA)
    cv2.line(vis, (x, center_y), (x + w, center_y), (255, 255, 0), 2, cv2.LINE_AA)
    
    # Draw diameter line
    if feret_points and len(feret_points) == 2:
        p1, p2 = feret_points
        p1 = tuple(map(int, p1))
        p2 = tuple(map(int, p2))
        cv2.line(vis, p1, p2, (255, 0, 255), 2, cv2.LINE_AA)
        cv2.circle(vis, p1, 4, (255, 0, 255), -1)
        cv2.circle(vis, p2, 4, (255, 0, 255), -1)
    
    # Calculate percentages
    a_percent = normalize_to_percentage('asymmetry', metrics.get('asymmetry_index', 0))
    b_percent = normalize_to_percentage('border', metrics.get('border_irregularity', 1.0))
    c_percent = normalize_to_percentage('color', metrics.get('color_variation', 0))
    d_percent = normalize_to_percentage('diameter', metrics.get('max_diameter_mm', 0))
    
    # Create info panel overlay
    panel_height = 180
    panel = np.zeros((panel_height, vis.shape[1], 3), dtype=np.uint8)
    panel[:] = (40, 40, 40)  # Dark gray background
    
    # Add ABCD info to panel
    y_offset = 35
    cv2.putText(panel, "ABCD Analysis", (10, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    y_offset += 35
    cv2.putText(panel, f"A - Asymmetry: {a_percent:.1f}%", (10, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 255), 1)
    
    y_offset += 30
    cv2.putText(panel, f"B - Border: {b_percent:.1f}%", (10, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, border_color, 1)
    
    y_offset += 30
    cv2.putText(panel, f"C - Color Variation: {c_percent:.1f}%", (10, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 100), 1)
    
    y_offset += 30
    cv2.putText(panel, f"D - Diameter: {d_percent:.1f}% ({metrics.get('max_diameter_mm', 0):.1f}mm)", 
                (10, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 1)
    
    # Combine image and panel
    result = np.vstack([vis, panel])
    
    # Encode to base64
    _, buffer = cv2.imencode('.jpg', result)
    img_base64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')
    
    return img_base64


def generate_all_visualizations(mask, original_image, metrics):
    """
    Generate all ABCD visualizations
    
    Args:
        mask: Binary mask of lesion (uint8)
        original_image: Original BGR image
        metrics: Dictionary of ABCD metrics including:
            - asymmetry_index
            - horizontal_asymmetry
            - vertical_asymmetry
            - border_irregularity
            - color_variation
            - max_diameter_mm
            - min_diameter_mm
            - max_feret_points (optional)
        
    Returns:
        dict: Dictionary containing all visualization base64 strings and percentages
    """
    feret_points = metrics.get('max_feret_points')
    
    # Generate individual visualizations
    asymmetry_img = visualize_asymmetry(
        mask, original_image,
        metrics.get('horizontal_asymmetry', 0),
        metrics.get('vertical_asymmetry', 0)
    )
    
    diameter_img = visualize_diameter(
        mask, original_image,
        metrics.get('max_diameter_mm', 0),
        metrics.get('min_diameter_mm', 0),
        feret_points
    )
    
    composite_img = create_abcd_composite(
        mask, original_image,
        metrics,
        feret_points
    )
    
    # Calculate percentages
    percentages = {
        'asymmetry': normalize_to_percentage('asymmetry', metrics.get('asymmetry_index', 0)),
        'border': normalize_to_percentage('border', metrics.get('border_irregularity', 1.0)),
        'color': normalize_to_percentage('color', metrics.get('color_variation', 0)),
        'diameter': normalize_to_percentage('diameter', metrics.get('max_diameter_mm', 0))
    }
    
    return {
        'asymmetry_image': asymmetry_img,
        'diameter_image': diameter_img,
        'composite_image': composite_img,
        'percentages': percentages
    }
