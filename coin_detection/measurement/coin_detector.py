"""
Coin Detector - Detects coins using Hough Circle Transform and validates detection
"""

import cv2
import numpy as np
try:
    from coin_detection.config import VALIDATION
    from coin_detection.utils.geometry import calculate_circularity, calculate_coverage
except ImportError:
    from config import VALIDATION
    from utils.geometry import calculate_circularity, calculate_coverage


class CoinDetector:
    def __init__(self, coin_diameter_mm, reference_circle_x, reference_circle_y, reference_circle_r):
        """
        Initialize coin detector
        
        Args:
            coin_diameter_mm: Expected coin diameter in millimeters
            reference_circle_x, reference_circle_y: Center of reference circle
            reference_circle_r: Radius of reference circle
        """
        self.coin_diameter_mm = coin_diameter_mm
        self.ref_circle_x = reference_circle_x
        self.ref_circle_y = reference_circle_y
        self.ref_circle_r = reference_circle_r
        
        # Hough Circle parameters from config
        self.dp = VALIDATION["hough_dp"]
        self.min_dist = VALIDATION["hough_min_dist"]
        self.param1 = VALIDATION["hough_param1"]
        self.param2 = VALIDATION["hough_param2"]
        self.min_radius = VALIDATION["hough_min_radius"]
        self.max_radius = VALIDATION["hough_max_radius"]
        
        # Validation thresholds
        self.min_coverage = VALIDATION["min_coin_coverage"]
        self.min_circularity = VALIDATION["min_circularity"]
        
        # Detection state
        self.last_detected_coin = None
        self.mm_per_pixel = None
    
    def detect_coin(self, frame, roi=None):
        """
        Detect coin in frame using Hough Circle Transform
        
        Args:
            frame: Input frame (BGR)
            roi: Optional region of interest (x, y, w, h) to search within
        
        Returns:
            dict: Detection result with coin parameters or None if not detected
                {
                    "detected": bool,
                    "x": float,
                    "y": float,
                    "radius": float,
                    "diameter_pixels": float,
                    "coverage": float,
                    "mm_per_pixel": float,
                    "warnings": list
                }
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for better contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Apply bilateral filter to reduce noise while preserving edges
        # This is better than Gaussian blur for circle detection
        blurred = cv2.bilateralFilter(enhanced, 9, 75, 75)
        
        # Extract ROI if specified
        # Extract ROI if specified
        if roi:
            x, y, w, h = roi
            search_region = blurred[y:y+h, x:x+w]
            offset_x, offset_y = x, y
        else:
            # Search in reference circle area
            x1 = max(0, self.ref_circle_x - self.ref_circle_r - 20)
            y1 = max(0, self.ref_circle_y - self.ref_circle_r - 20)
            x2 = min(frame.shape[1], self.ref_circle_x + self.ref_circle_r + 20)
            y2 = min(frame.shape[0], self.ref_circle_y + self.ref_circle_r + 20)
            search_region = blurred[y1:y2, x1:x2]
            offset_x, offset_y = x1, y1
        
        # Detect circles using Hough Transform
        circles = cv2.HoughCircles(
            search_region,
            cv2.HOUGH_GRADIENT,
            dp=self.dp,
            minDist=self.min_dist,
            param1=self.param1,
            param2=self.param2,
            minRadius=self.min_radius,
            maxRadius=self.max_radius
        )
        
        if circles is None:
            return {
                "detected": False,
                "warnings": ["No coin detected - place coin in yellow circle"]
            }
        
        # Convert to proper format
        circles = np.round(circles[0, :]).astype("int")
        
        # Find the best circle (closest to reference circle center)
        best_circle = None
        best_distance = float('inf')
        
        for (cx, cy, r) in circles:
            # Adjust coordinates to full frame
            cx_full = cx + offset_x
            cy_full = cy + offset_y
            
            # Calculate distance from reference circle center
            distance = np.sqrt((cx_full - self.ref_circle_x)**2 + (cy_full - self.ref_circle_y)**2)
            
            if distance < best_distance:
                best_distance = distance
                best_circle = (cx_full, cy_full, r)
        
        if best_circle is None:
            return {
                "detected": False,
                "warnings": ["No valid coin detected"]
            }
        
        # Validate the detected coin
        validation_result = self._validate_coin(frame, best_circle)
        
        if validation_result["valid"]:
            # Calculate mm per pixel
            coin_x, coin_y, coin_r = best_circle
            diameter_pixels = coin_r * 2
            mm_per_pixel = self.coin_diameter_mm / diameter_pixels
            
            self.last_detected_coin = best_circle
            self.mm_per_pixel = mm_per_pixel
            
            return {
                "detected": True,
                "x": coin_x,
                "y": coin_y,
                "radius": coin_r,
                "diameter_pixels": diameter_pixels,
                "coverage": validation_result["coverage"],
                "mm_per_pixel": mm_per_pixel,
                "warnings": validation_result["warnings"]
            }
        else:
            return {
                "detected": False,
                "warnings": validation_result["warnings"]
            }
    
    def _validate_coin(self, frame, circle):
        """
        Validate detected coin
        
        Args:
            frame: Input frame
            circle: Detected circle (x, y, r)
        
        Returns:
            dict: Validation result
        """
        coin_x, coin_y, coin_r = circle
        warnings = []
        
        # Check coverage (how much of coin is inside reference circle)
        coverage = calculate_coverage(
            coin_x, coin_y, coin_r,
            self.ref_circle_x, self.ref_circle_y, self.ref_circle_r
        )
        
        if coverage < self.min_coverage:
            warnings.append(f"Coin not fully in circle ({coverage*100:.0f}% coverage)")
            return {"valid": False, "coverage": coverage, "warnings": warnings}
        
        # Check circularity by extracting contour
        # Create mask for the detected circle
        mask = np.zeros(frame.shape[:2], dtype=np.uint8)
        cv2.circle(mask, (int(coin_x), int(coin_y)), int(coin_r), 255, -1)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            circularity = calculate_circularity(contours[0])
            
            if circularity < self.min_circularity:
                warnings.append(f"Detected shape not circular enough ({circularity:.2f})")
                return {"valid": False, "coverage": coverage, "warnings": warnings}
        
        # All validations passed
        if coverage < 0.95:
            warnings.append("Coin slightly outside circle - adjust position")
        
        return {"valid": True, "coverage": coverage, "warnings": warnings}
    
    def get_scale_factor(self):
        """
        Get the current mm per pixel scale factor
        
        Returns:
            float or None: mm per pixel, or None if no coin detected
        """
        return self.mm_per_pixel
    
    def get_last_detection(self):
        """
        Get the last detected coin parameters
        
        Returns:
            tuple or None: (x, y, radius) or None
        """
        return self.last_detected_coin
