"""
Quality Checker - Assesses image quality for blur, focus, and lighting
"""

import cv2
import numpy as np
from config import VALIDATION


class QualityChecker:
    def __init__(self):
        self.blur_threshold = VALIDATION["blur_threshold"]
        self.blur_warning_threshold = VALIDATION["blur_warning_threshold"]
        self.min_brightness = VALIDATION["min_brightness"]
        self.max_brightness = VALIDATION["max_brightness"]
    
    def calculate_blur_score(self, frame, roi=None):
        """
        Calculate blur score using Laplacian variance
        Higher score = sharper image
        
        Args:
            frame: Input frame (BGR or grayscale)
            roi: Optional region of interest (x, y, w, h)
        
        Returns:
            float: Blur score (Laplacian variance)
        """
        # Convert to grayscale if needed
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        # Extract ROI if specified
        if roi is not None:
            x, y, w, h = roi
            gray = gray[y:y+h, x:x+w]
        
        # Calculate Laplacian variance
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()
        
        return variance
    
    def is_blurry(self, frame, roi=None):
        """
        Check if frame is too blurry
        
        Args:
            frame: Input frame
            roi: Optional region of interest
        
        Returns:
            tuple: (is_blurry, blur_score)
        """
        blur_score = self.calculate_blur_score(frame, roi)
        is_blurry = blur_score < self.blur_threshold
        return is_blurry, blur_score
    
    def get_blur_status(self, blur_score):
        """
        Get blur status as string
        
        Args:
            blur_score: Blur score from calculate_blur_score
        
        Returns:
            str: Status ("SHARP", "OK", "BLURRY")
        """
        if blur_score >= self.blur_warning_threshold:
            return "SHARP"
        elif blur_score >= self.blur_threshold:
            return "OK"
        else:
            return "BLURRY"
    
    def check_lighting(self, frame):
        """
        Check if lighting conditions are adequate
        
        Args:
            frame: Input frame (BGR)
        
        Returns:
            tuple: (is_good, mean_brightness, status_message)
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate mean brightness
        mean_brightness = np.mean(gray)
        
        # Check if within acceptable range
        is_good = self.min_brightness <= mean_brightness <= self.max_brightness
        
        # Generate status message
        if mean_brightness < self.min_brightness:
            status = "Too dark - increase lighting"
        elif mean_brightness > self.max_brightness:
            status = "Too bright - reduce lighting"
        else:
            status = "Good lighting"
        
        return is_good, mean_brightness, status
    
    def analyze_histogram(self, frame):
        """
        Analyze histogram for exposure issues
        
        Args:
            frame: Input frame (BGR)
        
        Returns:
            dict: Histogram analysis results
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        
        # Calculate histogram statistics
        total_pixels = gray.shape[0] * gray.shape[1]
        
        # Check for clipping (overexposure or underexposure)
        dark_pixels = np.sum(hist[:20]) / total_pixels
        bright_pixels = np.sum(hist[235:]) / total_pixels
        
        return {
            "dark_pixels_ratio": dark_pixels,
            "bright_pixels_ratio": bright_pixels,
            "is_underexposed": dark_pixels > 0.1,
            "is_overexposed": bright_pixels > 0.1
        }
    
    def check_focus_region(self, frame, x, y, width, height):
        """
        Check focus quality in a specific region
        
        Args:
            frame: Input frame
            x, y: Top-left corner of region
            width, height: Region dimensions
        
        Returns:
            tuple: (is_focused, blur_score, status)
        """
        roi = (x, y, width, height)
        blur_score = self.calculate_blur_score(frame, roi)
        is_focused = blur_score >= self.blur_threshold
        status = self.get_blur_status(blur_score)
        
        return is_focused, blur_score, status
    
    def get_quality_report(self, frame, coin_roi=None, lesion_roi=None):
        """
        Generate comprehensive quality report
        
        Args:
            frame: Input frame
            coin_roi: Coin region (x, y, w, h)
            lesion_roi: Lesion region (x, y, w, h)
        
        Returns:
            dict: Quality report with all metrics
        """
        report = {}
        
        # Overall blur
        overall_blur_score = self.calculate_blur_score(frame)
        report["overall_blur_score"] = overall_blur_score
        report["overall_blur_status"] = self.get_blur_status(overall_blur_score)
        
        # Coin region blur
        if coin_roi:
            coin_blur_score = self.calculate_blur_score(frame, coin_roi)
            report["coin_blur_score"] = coin_blur_score
            report["coin_blur_status"] = self.get_blur_status(coin_blur_score)
        
        # Lesion region blur
        if lesion_roi:
            lesion_blur_score = self.calculate_blur_score(frame, lesion_roi)
            report["lesion_blur_score"] = lesion_blur_score
            report["lesion_blur_status"] = self.get_blur_status(lesion_blur_score)
        
        # Lighting
        is_good_lighting, brightness, lighting_status = self.check_lighting(frame)
        report["lighting_good"] = is_good_lighting
        report["mean_brightness"] = brightness
        report["lighting_status"] = lighting_status
        
        # Histogram analysis
        hist_analysis = self.analyze_histogram(frame)
        report["histogram"] = hist_analysis
        
        # Overall quality assessment
        warnings = []
        if overall_blur_score < self.blur_threshold:
            warnings.append("Image is blurry - hold camera steady")
        if not is_good_lighting:
            warnings.append(lighting_status)
        if hist_analysis["is_underexposed"]:
            warnings.append("Image underexposed")
        if hist_analysis["is_overexposed"]:
            warnings.append("Image overexposed")
        
        report["warnings"] = warnings
        report["is_acceptable"] = len(warnings) == 0
        
        return report
