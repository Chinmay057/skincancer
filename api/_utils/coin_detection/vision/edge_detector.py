"""
Edge Detector - Enhanced edge detection pipeline for magnetic lasso tool
Provides Canny edges, gradient maps, and cost maps for intelligent scissors
"""

import cv2
import numpy as np


class EdgeDetector:
    def __init__(self, canny_low=50, canny_high=150, gaussian_kernel=5, clahe_clip_limit=3.0):
        """
        Initialize edge detector
        
        Args:
            canny_low: Lower threshold for Canny edge detection
            canny_high: Upper threshold for Canny edge detection
            gaussian_kernel: Kernel size for Gaussian blur (odd number)
            clahe_clip_limit: Clip limit for CLAHE contrast enhancement
        """
        self.canny_low = canny_low
        self.canny_high = canny_high
        self.gaussian_kernel = gaussian_kernel
        self.clahe_clip_limit = clahe_clip_limit
        
        # Cached results
        self.preprocessed_image = None
        self.edge_map = None
        self.gradient_magnitude = None
        self.gradient_direction = None
        self.cost_map = None
    
    def preprocess_image(self, image):
        """
        Pre-process image for edge detection
        
        Args:
            image: Input image (BGR)
        
        Returns:
            numpy.ndarray: Preprocessed grayscale image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (self.gaussian_kernel, self.gaussian_kernel), 0)
        
        # Apply CLAHE for contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=self.clahe_clip_limit, tileGridSize=(8, 8))
        enhanced = clahe.apply(blurred)
        
        self.preprocessed_image = enhanced
        return enhanced
    
    def detect_edges(self, image=None):
        """
        Detect edges using Canny edge detection
        
        Args:
            image: Input image (uses preprocessed if None)
        
        Returns:
            numpy.ndarray: Binary edge map
        """
        if image is None:
            if self.preprocessed_image is None:
                raise ValueError("No preprocessed image available")
            image = self.preprocessed_image
        
        # Canny edge detection
        edges = cv2.Canny(image, self.canny_low, self.canny_high)
        
        self.edge_map = edges
        return edges
    
    def calculate_gradients(self, image=None):
        """
        Calculate gradient magnitude and direction
        
        Args:
            image: Input image (uses preprocessed if None)
        
        Returns:
            tuple: (gradient_magnitude, gradient_direction)
        """
        if image is None:
            if self.preprocessed_image is None:
                raise ValueError("No preprocessed image available")
            image = self.preprocessed_image
        
        # Sobel gradients
        grad_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
        
        # Magnitude and direction
        magnitude = np.sqrt(grad_x**2 + grad_y**2)
        direction = np.arctan2(grad_y, grad_x)
        
        # Normalize magnitude to 0-1
        if magnitude.max() > 0:
            magnitude = magnitude / magnitude.max()
        
        self.gradient_magnitude = magnitude
        self.gradient_direction = direction
        
        return magnitude, direction
    
    def create_cost_map(self, edge_strength_weight=0.7, gradient_weight=0.2, distance_weight=0.1):
        """
        Create cost map for intelligent scissors algorithm
        Lower cost = more likely to be part of lesion boundary
        
        Args:
            edge_strength_weight: Weight for edge strength component
            gradient_weight: Weight for gradient component
            distance_weight: Weight for distance component
        
        Returns:
            numpy.ndarray: Cost map (float32)
        """
        if self.edge_map is None or self.gradient_magnitude is None:
            raise ValueError("Edge map and gradients must be computed first")
        
        # Normalize edge map to 0-1
        edge_normalized = self.edge_map.astype(np.float32) / 255.0
        
        # Invert edge strength (strong edge = low cost)
        edge_cost = 1.0 - edge_normalized
        
        # Gradient cost (high gradient = low cost)
        gradient_cost = 1.0 - self.gradient_magnitude
        
        # Distance cost (constant for now, can be modified per-pixel)
        distance_cost = np.ones_like(edge_cost) * 0.5
        
        # Combine costs
        cost_map = (edge_strength_weight * edge_cost + 
                   gradient_weight * gradient_cost + 
                   distance_weight * distance_cost)
        
        # Ensure positive costs
        cost_map = np.maximum(cost_map, 0.01)
        
        self.cost_map = cost_map.astype(np.float32)
        return self.cost_map
    
    def process_image(self, image, edge_strength_weight=0.7, gradient_weight=0.2, distance_weight=0.1):
        """
        Complete processing pipeline
        
        Args:
            image: Input image (BGR)
            edge_strength_weight: Weight for edge strength
            gradient_weight: Weight for gradient
            distance_weight: Weight for distance
        
        Returns:
            dict: All computed maps
        """
        # Pre-process
        preprocessed = self.preprocess_image(image)
        
        # Detect edges
        edges = self.detect_edges(preprocessed)
        
        # Calculate gradients
        magnitude, direction = self.calculate_gradients(preprocessed)
        
        # Create cost map
        cost_map = self.create_cost_map(edge_strength_weight, gradient_weight, distance_weight)
        
        return {
            "preprocessed": preprocessed,
            "edges": edges,
            "gradient_magnitude": magnitude,
            "gradient_direction": direction,
            "cost_map": cost_map
        }
    
    def adjust_edge_strength(self, strength_factor):
        """
        Adjust edge detection sensitivity
        
        Args:
            strength_factor: 0.0 (weak) to 1.0 (strong)
        """
        # Adjust Canny thresholds
        base_low = 50
        base_high = 150
        
        self.canny_low = int(base_low * (0.5 + strength_factor * 0.5))
        self.canny_high = int(base_high * (0.5 + strength_factor * 0.5))
    
    def get_edge_strength_at_point(self, x, y):
        """
        Get edge strength at a specific point
        
        Args:
            x, y: Pixel coordinates
        
        Returns:
            float: Edge strength (0-1)
        """
        if self.edge_map is None:
            return 0.0
        
        h, w = self.edge_map.shape
        if 0 <= y < h and 0 <= x < w:
            return self.edge_map[y, x] / 255.0
        return 0.0
    
    def visualize_edges(self, image, overlay_alpha=0.5):
        """
        Create visualization of edges overlaid on original image
        
        Args:
            image: Original image (BGR)
            overlay_alpha: Transparency of edge overlay
        
        Returns:
            numpy.ndarray: Visualization image
        """
        if self.edge_map is None:
            return image.copy()
        
        # Create colored edge overlay
        edge_colored = cv2.cvtColor(self.edge_map, cv2.COLOR_GRAY2BGR)
        edge_colored[:, :, 0] = 0  # Remove blue channel
        edge_colored[:, :, 1] = self.edge_map  # Green channel
        edge_colored[:, :, 2] = self.edge_map  # Red channel (makes it yellow)
        
        # Blend with original
        result = cv2.addWeighted(image, 1.0, edge_colored, overlay_alpha, 0)
        
        return result
