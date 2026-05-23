"""
Camera Manager - Handles camera initialization, frame capture, and cleanup
"""

import cv2
import numpy as np
from config import CAMERA_CONFIG


class CameraManager:
    def __init__(self, camera_index=None):
        """
        Initialize camera manager
        
        Args:
            camera_index: Camera device index (uses config default if None)
        """
        self.camera_index = camera_index if camera_index is not None else CAMERA_CONFIG["camera_index"]
        self.cap = None
        self.is_initialized = False
        
    def initialize(self):
        """
        Initialize camera with optimal settings
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                print(f"Error: Could not open camera {self.camera_index}")
                return False
            
            # Set resolution
            width, height = CAMERA_CONFIG["resolution"]
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            
            # Set FPS
            self.cap.set(cv2.CAP_PROP_FPS, CAMERA_CONFIG["fps"])
            
            # Enable autofocus if configured
            if CAMERA_CONFIG.get("autofocus", True):
                # Note: Autofocus control varies by camera
                # This may not work on all cameras
                try:
                    self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
                except:
                    pass  # Ignore if not supported
            
            self.is_initialized = True
            print(f"Camera initialized: {width}x{height} @ {CAMERA_CONFIG['fps']} FPS")
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def read_frame(self):
        """
        Capture a frame from the camera
        
        Returns:
            tuple: (success, frame) where success is bool and frame is numpy array
        """
        if not self.is_initialized or self.cap is None:
            return False, None
        
        ret, frame = self.cap.read()
        return ret, frame
    
    def get_frame_dimensions(self):
        """
        Get current frame dimensions
        
        Returns:
            tuple: (width, height)
        """
        if not self.is_initialized or self.cap is None:
            return CAMERA_CONFIG["resolution"]
        
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return width, height
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            self.is_initialized = False
            print("Camera released")
    
    def __enter__(self):
        """Context manager entry"""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()


def preprocess_frame(frame, denoise=False, enhance_contrast=False):
    """
    Preprocess frame for better detection
    
    Args:
        frame: Input frame
        denoise: Apply denoising
        enhance_contrast: Apply contrast enhancement
    
    Returns:
        numpy.ndarray: Preprocessed frame
    """
    processed = frame.copy()
    
    # Denoise
    if denoise:
        processed = cv2.fastNlMeansDenoisingColored(processed, None, 10, 10, 7, 21)
    
    # Enhance contrast
    if enhance_contrast:
        lab = cv2.cvtColor(processed, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        processed = cv2.merge([l, a, b])
        processed = cv2.cvtColor(processed, cv2.COLOR_LAB2BGR)
    
    return processed
