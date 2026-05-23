"""
Configuration file for Coin-Guided Lesion Measurement System
Contains coin specifications, camera settings, UI constants, and validation thresholds
"""

# ============================================================================
# COIN SPECIFICATIONS
# ============================================================================

COIN_DATABASE = {
    "₹1": {
        "diameter_mm": 25,
        "display_name": "₹1 (25mm)"
    },
    "₹2": {
        "diameter_mm": 27,
        "display_name": "₹2 (27mm)"
    },
    "₹5": {
        "diameter_mm": 23,
        "display_name": "₹5 (23mm)"
    },
    "₹10": {
        "diameter_mm": 27,
        "display_name": "₹10 (27mm)"
    }
}

# ============================================================================
# CAMERA SETTINGS
# ============================================================================

CAMERA_CONFIG = {
    "camera_index": 0,  # Default camera
    "resolution": (1280, 720),  # Width x Height
    "fps": 30,
    "focal_distance_cm": 10,  # Recommended distance from subject
    "autofocus": True
}

# ============================================================================
# UI LAYOUT CONSTANTS
# ============================================================================

# Window settings
WINDOW_NAME = "Coin-Guided Lesion Measurement"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

# Coin reference circle (left side)
COIN_CIRCLE = {
    "center_x": 250,  # Left side of screen
    "center_y": 360,  # Vertical center
    "radius": 100,  # Will be adjusted based on expected coin size
    "color": (0, 255, 255),  # Yellow in BGR
    "thickness": 3
}

# Lesion box (right side) - initial position
LESION_BOX_INITIAL = {
    "x": 700,  # Right side of screen
    "y": 260,
    "width": 200,
    "height": 200,
    "color": (0, 255, 0),  # Green in BGR
    "thickness": 2,
    "min_size": 50,  # Minimum box dimension
    "handle_size": 10  # Size of corner handles for resizing
}

# Metrics panel
METRICS_PANEL = {
    "x": 50,
    "y": 550,
    "width": 400,
    "height": 150,
    "bg_color": (40, 40, 40),  # Dark gray
    "text_color": (255, 255, 255),  # White
    "font": 0,  # cv2.FONT_HERSHEY_SIMPLEX
    "font_scale": 0.6,
    "line_spacing": 30
}

# Colors for visual feedback
COLORS = {
    "coin_circle": (0, 255, 255),  # Yellow
    "coin_detected": (0, 255, 0),  # Green
    "lesion_box_normal": (0, 255, 0),  # Green
    "lesion_box_overlap": (0, 0, 255),  # Red
    "warning": (0, 165, 255),  # Orange
    "error": (0, 0, 255),  # Red
    "success": (0, 255, 0),  # Green
    "text": (255, 255, 255)  # White
}

# ============================================================================
# VALIDATION THRESHOLDS
# ============================================================================

VALIDATION = {
    # Blur detection (Laplacian variance)
    "blur_threshold": 100,  # Lower = more blurry
    "blur_warning_threshold": 150,
    
    # Coin coverage (percentage inside circle)
    "min_coin_coverage": 0.90,  # 90% of coin must be inside circle
    
    # Circularity check (0 = line, 1 = perfect circle)
    "min_circularity": 0.75,
    
    # Lighting conditions (histogram analysis)
    "min_brightness": 50,
    "max_brightness": 200,
    
    # Hough Circle detection parameters
    "hough_dp": 1,
    "hough_min_dist": 50,
    "hough_param1": 50,
    "hough_param2": 20,  # Lowered from 30 for easier detection
    "hough_min_radius": 40,
    "hough_max_radius": 150,
    
    # Minimum distance between coin and lesion box (in mm)
    "min_coin_box_distance_mm": 3.0
}

# ============================================================================
# INTERACTION SETTINGS
# ============================================================================

INTERACTION = {
    "resize_handle_threshold": 15,  # Pixels from corner to activate resize
    "drag_threshold": 5,  # Minimum movement to register as drag
    "overlap_check_enabled": True
}

# ============================================================================
# OUTPUT SETTINGS
# ============================================================================

OUTPUT = {
    "save_directory": "measurements",
    "image_format": "png",
    "data_format": "json",
    "include_timestamp": True
}

# ============================================================================
# KEYBOARD SHORTCUTS
# ============================================================================

KEYS = {
    "quit": ord('q'),
    "capture": ord('c'),
    "reset": ord('r'),
    "help": ord('h'),
    "space": 32,  # Spacebar
    "undo": ord('u'),
    "save": ord('s'),
    # Shape tool selection
    "tool_1": ord('1'),  # Rectangle
    "tool_2": ord('2'),  # Ellipse
    "tool_3": ord('3'),  # Polygon
    "tool_4": ord('4'),  # Freehand
    "tool_5": ord('5')   # Magnetic Lasso
}

# ============================================================================
# LASSO TOOL CONFIGURATION
# ============================================================================

LASSO_CONFIG = {
    "path_color": (255, 255, 0),  # Cyan in BGR
    "anchor_color": (255, 255, 255),  # White
    "fill_color": (0, 255, 0),  # Green
    "fill_alpha": 0.3,
    "anchor_radius": 5,
    "path_thickness": 2,
    "closure_threshold": 15,  # pixels
    "min_area_pixels": 100
}

# ============================================================================
# EDGE DETECTION CONFIGURATION
# ============================================================================

EDGE_DETECTION = {
    "canny_low": 50,
    "canny_high": 150,
    "gaussian_kernel": 5,
    "clahe_clip_limit": 3.0,
    "edge_strength_weight": 0.7,
    "gradient_weight": 0.2,
    "distance_weight": 0.1
}

# ============================================================================
# ANNOTATION MODE CONFIGURATION
# ============================================================================

ANNOTATION_MODE = {
    "zoom_factor": 2.0,
    "zoom_window_size": 150,
    "edge_strength_default": 0.5,
    "undo_stack_size": 50,
    "show_edge_visualization": False,
    "enable_zoom": False,  # Picture-in-picture zoom
    "default_tool": "magnetic_lasso"  # Default shape tool
}

# ============================================================================
# SHAPE TOOLS CONFIGURATION
# ============================================================================

SHAPE_TOOLS = {
    "rectangle": {
        "name": "Rectangle",
        "color": (255, 0, 255),  # Magenta in BGR
        "thickness": 2,
        "shortcut_key": "1"
    },
    "ellipse": {
        "name": "Ellipse",
        "color": (255, 128, 0),  # Orange in BGR
        "thickness": 2,
        "shortcut_key": "2"
    },
    "polygon": {
        "name": "Polygon",
        "color": (0, 255, 255),  # Yellow in BGR
        "thickness": 2,
        "vertex_radius": 5,
        "closure_threshold": 15,
        "shortcut_key": "3"
    },
    "freehand": {
        "name": "Freehand",
        "color": (128, 0, 255),  # Purple in BGR
        "thickness": 2,
        "smoothing_enabled": True,
        "smoothing_window": 5,
        "shortcut_key": "4"
    },
    "magnetic_lasso": {
        "name": "Magnetic Lasso",
        "color": (255, 255, 0),  # Cyan in BGR
        "thickness": 2,
        "anchor_radius": 5,
        "closure_threshold": 15,
        "edge_strength_default": 0.5,
        "shortcut_key": "5"
    }
}

