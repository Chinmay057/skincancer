"""
Lesion Calculator - Converts lesion box dimensions from pixels to millimeters
"""

import cv2
import numpy as np


class LesionCalculator:
    def __init__(self):
        self.mm_per_pixel = None
    
    def set_scale_factor(self, mm_per_pixel):
        """
        Set the scale factor for pixel-to-mm conversion
        
        Args:
            mm_per_pixel: Scale factor from coin detection
        """
        self.mm_per_pixel = mm_per_pixel
    
    def calculate_dimensions(self, width_pixels, height_pixels):
        """
        Calculate lesion dimensions in millimeters (rectangle-based)
        
        Args:
            width_pixels: Lesion box width in pixels
            height_pixels: Lesion box height in pixels
        
        Returns:
            dict: Lesion measurements
                {
                    "width_mm": float,
                    "height_mm": float,
                    "area_mm2": float,
                    "area_cm2": float
                }
        """
        if self.mm_per_pixel is None:
            return {
                "width_mm": 0,
                "height_mm": 0,
                "area_mm2": 0,
                "area_cm2": 0
            }
        
        # Convert to millimeters
        width_mm = width_pixels * self.mm_per_pixel
        height_mm = height_pixels * self.mm_per_pixel
        
        # Calculate area
        area_mm2 = width_mm * height_mm
        area_cm2 = area_mm2 / 100  # 1 cm² = 100 mm²
        
        return {
            "width_mm": width_mm,
            "height_mm": height_mm,
            "area_mm2": area_mm2,
            "area_cm2": area_cm2
        }
    
    def calculate_irregular_area(self, frame, x, y, width, height, threshold_method='otsu'):
        """
        Calculate area of irregular lesion shape using contour/mask
        (Optional advanced feature)
        
        Args:
            frame: Input frame (BGR)
            x, y: Top-left corner of lesion box
            width, height: Box dimensions
            threshold_method: 'otsu', 'adaptive', or 'manual'
        
        Returns:
            dict: Lesion measurements including contour-based area
        """
        if self.mm_per_pixel is None:
            return self.calculate_dimensions(width, height)
        
        # Extract ROI
        roi = frame[y:y+height, x:x+width]
        
        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to segment lesion
        if threshold_method == 'otsu':
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        elif threshold_method == 'adaptive':
            binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                          cv2.THRESH_BINARY, 11, 2)
        else:
            _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            # Fallback to rectangle-based calculation
            return self.calculate_dimensions(width, height)
        
        # Find largest contour (assumed to be the lesion)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate contour area in pixels
        area_pixels = cv2.contourArea(largest_contour)
        
        # Convert to mm²
        area_mm2 = area_pixels * (self.mm_per_pixel ** 2)
        area_cm2 = area_mm2 / 100
        
        # Calculate bounding rectangle for width/height
        rect_x, rect_y, rect_w, rect_h = cv2.boundingRect(largest_contour)
        width_mm = rect_w * self.mm_per_pixel
        height_mm = rect_h * self.mm_per_pixel
        
        return {
            "width_mm": width_mm,
            "height_mm": height_mm,
            "area_mm2": area_mm2,
            "area_cm2": area_cm2,
            "method": "contour",
            "contour": largest_contour
        }
    
    def format_measurement_data(self, coin_data, lesion_box, lesion_measurements):
        """
        Format complete measurement data for export
        
        Args:
            coin_data: Coin detection data
            lesion_box: Lesion box parameters (x, y, width, height)
            lesion_measurements: Lesion measurement results
        
        Returns:
            dict: Complete formatted measurement data
        """
        x, y, width, height = lesion_box
        
        return {
            "coin": {
                "diameter_mm": coin_data.get("diameter_mm"),
                "diameter_pixels": coin_data.get("diameter_pixels"),
                "mm_per_pixel": coin_data.get("mm_per_pixel")
            },
            "lesion": {
                "position": {
                    "x": x,
                    "y": y
                },
                "dimensions_pixels": {
                    "width": width,
                    "height": height
                },
                "dimensions_mm": {
                    "width": lesion_measurements["width_mm"],
                    "height": lesion_measurements["height_mm"]
                },
                "area": {
                    "mm2": lesion_measurements["area_mm2"],
                    "cm2": lesion_measurements["area_cm2"]
                }
            }
        }
    
    def get_measurement_summary(self, lesion_measurements):
        """
        Get human-readable measurement summary
        
        Args:
            lesion_measurements: Lesion measurement results
        
        Returns:
            str: Formatted summary string
        """
        width = lesion_measurements["width_mm"]
        height = lesion_measurements["height_mm"]
        area_mm2 = lesion_measurements["area_mm2"]
        area_cm2 = lesion_measurements["area_cm2"]
        
        summary = f"Lesion Measurements:\n"
        summary += f"  Width:  {width:.2f} mm\n"
        summary += f"  Height: {height:.2f} mm\n"
        summary += f"  Area:   {area_mm2:.2f} mm² ({area_cm2:.3f} cm²)"
        
        return summary
    
    def calculate_mask_area(self, mask):
        """
        Calculate area from binary mask
        
        Args:
            mask: Binary mask (uint8)
        
        Returns:
            dict: Area measurements in pixels, mm², and cm²
        """
        # Count pixels in mask
        area_pixels = np.count_nonzero(mask)
        
        # Convert to mm² if scale factor is available
        if self.mm_per_pixel is not None:
            area_mm2 = area_pixels * (self.mm_per_pixel ** 2)
            area_cm2 = area_mm2 / 100
        else:
            # No scale factor - use pixels as "mm" for relative measurements
            area_mm2 = float(area_pixels)
            area_cm2 = area_mm2 / 100
        
        return {
            "area_pixels": area_pixels,
            "area_mm2": area_mm2,
            "area_cm2": area_cm2
        }
    
    def calculate_feret_diameters(self, mask):
        """
        Calculate maximum and minimum Feret diameters
        
        Args:
            mask: Binary mask (uint8)
        
        Returns:
            dict: Max and min Feret diameters in pixels and mm
        """
        # Find contour from mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        
        if not contours:
            return {"max_diameter_px": 0, "max_diameter_mm": 0,
                   "min_diameter_px": 0, "min_diameter_mm": 0}
        
        # Get largest contour
        contour = max(contours, key=cv2.contourArea)
        
        # Reshape contour for easier processing
        points = contour.reshape(-1, 2)
        
        # Calculate all pairwise distances (max Feret)
        max_distance = 0
        max_pair = None
        
        # Optimize by sampling points if contour is very large
        if len(points) > 200:
            step = len(points) // 100
            sample_points = points[::step]
        else:
            sample_points = points
        
        for i, p1 in enumerate(sample_points):
            for p2 in sample_points[i+1:]:
                dist = np.linalg.norm(p1 - p2)
                if dist > max_distance:
                    max_distance = dist
                    max_pair = (p1, p2)
        
        max_diameter_px = max_distance
        
        # Convert to mm if scale factor is available
        if self.mm_per_pixel is not None:
            max_diameter_mm = max_diameter_px * self.mm_per_pixel
        else:
            # No scale factor - use pixels as "mm" for relative measurements
            max_diameter_mm = max_diameter_px
        
        # Calculate min Feret (minimum width)
        # Use rotated rectangle as approximation
        rect = cv2.minAreaRect(contour)
        width, height = rect[1]
        min_diameter_px = min(width, height)
        
        if self.mm_per_pixel is not None:
            min_diameter_mm = min_diameter_px * self.mm_per_pixel
        else:
            min_diameter_mm = min_diameter_px
        
        return {
            "max_diameter_px": max_diameter_px,
            "max_diameter_mm": max_diameter_mm,
            "min_diameter_px": min_diameter_px,
            "min_diameter_mm": min_diameter_mm,
            "max_pair": max_pair  # For visualization
        }
    
    def calculate_perimeter(self, mask):
        """
        Calculate perimeter from mask
        
        Args:
            mask: Binary mask (uint8)
        
        Returns:
            dict: Perimeter in pixels and mm
        """
        # Find contour
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        
        if not contours:
            return {"perimeter_px": 0, "perimeter_mm": 0}
        
        # Get largest contour
        contour = max(contours, key=cv2.contourArea)
        
        # Calculate perimeter in pixels
        perimeter_px = cv2.arcLength(contour, True)
        
        # Convert to mm if scale factor is available
        if self.mm_per_pixel is not None:
            perimeter_mm = perimeter_px * self.mm_per_pixel
        else:
            # No scale factor - use pixels as "mm" for relative measurements
            perimeter_mm = perimeter_px
        
        return {
            "perimeter_px": perimeter_px,
            "perimeter_mm": perimeter_mm
        }
    
    def calculate_asymmetry_index(self, mask):
        """
        Calculate asymmetry index by comparing halves of the lesion
        
        Args:
            mask: Binary mask (uint8)
        
        Returns:
            dict: Asymmetry scores for horizontal and vertical axes
        """
        if mask is None or mask.sum() == 0:
            return {"horizontal_asymmetry": 0, "vertical_asymmetry": 0, "overall_asymmetry": 0}
        
        h, w = mask.shape
        
        # Horizontal asymmetry (left vs right)
        left_half = mask[:, :w//2]
        right_half = mask[:, w//2:]
        right_half_flipped = np.flip(right_half, axis=1)
        
        # Resize to same size for comparison
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_width]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # Calculate difference
        h_diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float)).sum()
        h_total = left_half.sum() + right_half_flipped.sum()
        h_asymmetry = h_diff / h_total if h_total > 0 else 0
        
        # Vertical asymmetry (top vs bottom)
        top_half = mask[:h//2, :]
        bottom_half = mask[h//2:, :]
        bottom_half_flipped = np.flip(bottom_half, axis=0)
        
        # Resize to same size
        min_height = min(top_half.shape[0], bottom_half_flipped.shape[0])
        top_half = top_half[:min_height, :]
        bottom_half_flipped = bottom_half_flipped[:min_height, :]
        
        # Calculate difference
        v_diff = np.abs(top_half.astype(float) - bottom_half_flipped.astype(float)).sum()
        v_total = top_half.sum() + bottom_half_flipped.sum()
        v_asymmetry = v_diff / v_total if v_total > 0 else 0
        
        # Overall asymmetry (average)
        overall = (h_asymmetry + v_asymmetry) / 2
        
        return {
            "horizontal_asymmetry": float(h_asymmetry),
            "vertical_asymmetry": float(v_asymmetry),
            "overall_asymmetry": float(overall)
        }
    
    def calculate_border_irregularity(self, mask):
        """
        Calculate Border Irregularity using Compactness ratio
        Formula: (Perimeter^2) / (4 * pi * Area)
        - Circle = 1.0 (Regular)
        - Irregular Shape > 1.0 (e.g. > 1.2 is suspicious)
        
        Args:
            mask: Binary mask (uint8)
            
        Returns:
            float: Irregularity Index
        """
        if self.mm_per_pixel is None:
            return 0.0
            
        area_data = self.calculate_mask_area(mask)
        perimeter_data = self.calculate_perimeter(mask)
        
        # We need raw perimeter and area in same unit (e.g. pixels or mm - ratio is unitless)
        # Using mm is fine
        area = area_data["area_mm2"]
        perimeter = perimeter_data["perimeter_mm"]
        
        if area <= 0:
            return 0.0
            
        # Compactness = P^2 / (4 * pi * A)
        compactness = (perimeter ** 2) / (4 * np.pi * area)
        return float(compactness)

    def calculate_color_variation(self, image, mask):
        """
        Calculate Color Variation (Standard Deviation of RGB channels) within the lesion
        
        Args:
            image: Original BGR image (numpy array)
            mask: Binary mask (uint8) where lesion is white (255)
            
        Returns:
            float: Average standard deviation across B, G, R channels
        """
        if image is None or mask is None:
            return 0.0
            
        # Ensure mask is same size as image (or crop image to mask)
        if image.shape[:2] != mask.shape:
            # Resize mask to match image
            mask = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)

        # Extract pixels where mask is active
        # Flatten the mask to boolean index
        mask_bool = mask > 0
        lesion_pixels = image[mask_bool]
        
        if lesion_pixels.size == 0:
            return 0.0
            
        # Calculate std dev for each channel (B, G, R)
        # axis=0 means std dev down the column of pixels for each channel
        std_devs = np.std(lesion_pixels, axis=0)
        
        # Average of the 3 channels
        avg_std_dev = np.mean(std_devs)
        return float(avg_std_dev)

    def calculate_advanced_metrics(self, mask, image=None):
        """
        Calculate all advanced metrics from mask
        
        Args:
            mask: Binary mask (uint8)
            image: Optional original image (BGR) for color analysis
        
        Returns:
            dict: Complete set of advanced measurements
        """
        # Allow calculations even without mm_per_pixel (will use pixels instead)
        # The individual metric functions handle the None case
        
        # Calculate all metrics
        area = self.calculate_mask_area(mask)
        feret = self.calculate_feret_diameters(mask)
        perimeter = self.calculate_perimeter(mask)
        asymmetry = self.calculate_asymmetry_index(mask)
        border_irregularity = self.calculate_border_irregularity(mask)
        
        color_variation = 0.0
        if image is not None:
             color_variation = self.calculate_color_variation(image, mask)
        
        return {
            "area_mm2": area["area_mm2"],
            "area_cm2": area["area_cm2"],
            "max_diameter_mm": feret["max_diameter_mm"],
            "min_diameter_mm": feret["min_diameter_mm"],
            "perimeter_mm": perimeter["perimeter_mm"],
            "asymmetry_index": asymmetry["overall_asymmetry"],
            "horizontal_asymmetry": asymmetry["horizontal_asymmetry"],
            "vertical_asymmetry": asymmetry["vertical_asymmetry"],
            "border_irregularity": border_irregularity,
            "color_variation": color_variation,
            "max_feret_points": feret.get("max_pair")  # Add for visualization
        }
    
    def get_advanced_summary(self, metrics):
        """
        Get human-readable summary of advanced metrics
        
        Args:
            metrics: Advanced metrics dictionary
        
        Returns:
            str: Formatted summary
        """
        summary = "Advanced Lesion Metrics:\n"
        summary += f"  Area:         {metrics.get('area_mm2', 0):.2f} mm² ({metrics.get('area_cm2', 0):.3f} cm²)\n"
        summary += f"  Max Diameter: {metrics.get('max_diameter_mm', 0):.2f} mm\n"
        summary += f"  Min Diameter: {metrics.get('min_diameter_mm', 0):.2f} mm\n"
        summary += f"  Perimeter:    {metrics.get('perimeter_mm', 0):.2f} mm\n"
        summary += f"  Asymmetry:    {metrics.get('asymmetry_index', 0):.3f}"
        
        return summary
