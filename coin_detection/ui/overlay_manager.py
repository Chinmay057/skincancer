"""
Overlay Manager - Handles all visual overlays on the camera feed
Draws coin circle, lesion box, metrics panel, and visual feedback
"""

import cv2
import numpy as np
from config import COIN_CIRCLE, LESION_BOX_INITIAL, METRICS_PANEL, COLORS


class OverlayManager:
    def __init__(self, frame_width, frame_height):
        self.frame_width = frame_width
        self.frame_height = frame_height
        
    def draw_coin_circle(self, frame, center_x=None, center_y=None, radius=None, detected_coin=None):
        """
        Draw the yellow reference circle for coin placement
        
        Args:
            frame: Video frame to draw on
            center_x, center_y: Circle center (uses config default if None)
            radius: Circle radius (uses config default if None)
            detected_coin: If provided, also draw the detected coin outline
        """
        cx = center_x if center_x is not None else COIN_CIRCLE["center_x"]
        cy = center_y if center_y is not None else COIN_CIRCLE["center_y"]
        r = radius if radius is not None else COIN_CIRCLE["radius"]
        
        # Draw reference circle (yellow)
        cv2.circle(frame, (cx, cy), r, COIN_CIRCLE["color"], COIN_CIRCLE["thickness"])
        
        # Add label
        label = "Place coin here"
        cv2.putText(frame, label, (cx - 60, cy - r - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS["text"], 1)
        
        # Draw detected coin if provided
        if detected_coin is not None:
            det_x, det_y, det_r = detected_coin
            cv2.circle(frame, (int(det_x), int(det_y)), int(det_r), 
                      COLORS["coin_detected"], 2)
    
    def draw_lesion_box(self, frame, x, y, width, height, is_overlap=False, show_handles=True):
        """
        Draw the resizable lesion measurement box
        
        Args:
            frame: Video frame to draw on
            x, y: Top-left corner of box
            width, height: Box dimensions
            is_overlap: If True, draw in red to indicate overlap
            show_handles: If True, draw corner handles for resizing
        """
        color = COLORS["lesion_box_overlap"] if is_overlap else COLORS["lesion_box_normal"]
        
        # Draw main rectangle
        cv2.rectangle(frame, (x, y), (x + width, y + height), color, 
                     LESION_BOX_INITIAL["thickness"])
        
        # Add label
        label = "Lesion box" if not is_overlap else "OVERLAP!"
        cv2.putText(frame, label, (x, y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Draw corner handles for resizing
        if show_handles:
            handle_size = LESION_BOX_INITIAL["handle_size"]
            corners = [
                (x, y),  # Top-left
                (x + width, y),  # Top-right
                (x + width, y + height),  # Bottom-right
                (x, y + height)  # Bottom-left
            ]
            
            for corner_x, corner_y in corners:
                cv2.circle(frame, (corner_x, corner_y), handle_size // 2, 
                          color, -1)
    
    def draw_metrics_panel(self, frame, metrics_data):
        """
        Draw the live metrics display panel
        
        Args:
            frame: Video frame to draw on
            metrics_data: Dictionary with measurement data
                {
                    "coin_detected": bool,
                    "coin_diameter_px": float,
                    "mm_per_pixel": float,
                    "lesion_width_mm": float,
                    "lesion_height_mm": float,
                    "lesion_area_mm2": float,
                    "warnings": list of strings
                }
        """
        panel = METRICS_PANEL
        
        # Draw panel background
        cv2.rectangle(frame, 
                     (panel["x"], panel["y"]),
                     (panel["x"] + panel["width"], panel["y"] + panel["height"]),
                     panel["bg_color"], -1)
        
        # Draw border
        cv2.rectangle(frame, 
                     (panel["x"], panel["y"]),
                     (panel["x"] + panel["width"], panel["y"] + panel["height"]),
                     COLORS["text"], 2)
        
        # Starting position for text
        text_x = panel["x"] + 15
        text_y = panel["y"] + 30
        line_spacing = panel["line_spacing"]
        
        # Title
        cv2.putText(frame, "MEASUREMENTS", (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLORS["text"], 2)
        text_y += line_spacing
        
        # Check if coin is detected
        if not metrics_data.get("coin_detected", False):
            cv2.putText(frame, "Waiting for coin...", (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS["warning"], 1)
            return
        
        # Display scale
        mm_per_px = metrics_data.get("mm_per_pixel", 0)
        scale_text = f"Scale: {mm_per_px:.3f} mm/px"
        cv2.putText(frame, scale_text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS["text"], 1)
        text_y += line_spacing
        
        # Display lesion measurements
        width_mm = metrics_data.get("lesion_width_mm", 0)
        height_mm = metrics_data.get("lesion_height_mm", 0)
        area_mm2 = metrics_data.get("lesion_area_mm2", 0)
        
        cv2.putText(frame, f"Width:  {width_mm:.2f} mm", (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS["success"], 1)
        text_y += line_spacing
        
        cv2.putText(frame, f"Height: {height_mm:.2f} mm", (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS["success"], 1)
        text_y += line_spacing
        
        cv2.putText(frame, f"Area:   {area_mm2:.2f} mm²", (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS["success"], 1)
    
    def draw_warnings(self, frame, warnings):
        """
        Draw warning messages at the top of the frame
        
        Args:
            frame: Video frame to draw on
            warnings: List of warning strings
        """
        if not warnings:
            return
        
        y_pos = 30
        for warning in warnings:
            # Draw background for better visibility
            text_size = cv2.getTextSize(warning, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(frame, 
                         (10, y_pos - 20),
                         (20 + text_size[0], y_pos + 5),
                         (0, 0, 0), -1)
            
            # Draw warning text
            cv2.putText(frame, warning, (15, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLORS["warning"], 2)
            y_pos += 35
    
    def draw_instructions(self, frame):
        """
        Draw usage instructions at the bottom of the frame
        
        Args:
            frame: Video frame to draw on
        """
        instructions = [
            "Q: Quit | C: Capture | R: Reset | H: Help"
        ]
        
        y_pos = self.frame_height - 20
        for instruction in instructions:
            cv2.putText(frame, instruction, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS["text"], 1)
            y_pos += 25
    
    def draw_focus_indicator(self, frame, focus_score, threshold=100):
        """
        Draw focus quality indicator
        
        Args:
            frame: Video frame to draw on
            focus_score: Laplacian variance score
            threshold: Minimum acceptable score
        """
        x, y = self.frame_width - 150, 30
        
        # Determine color based on focus quality
        if focus_score >= threshold * 1.5:
            color = COLORS["success"]
            status = "SHARP"
        elif focus_score >= threshold:
            color = COLORS["warning"]
            status = "OK"
        else:
            color = COLORS["error"]
            status = "BLURRY"
        
        # Draw indicator
        text = f"Focus: {status}"
        cv2.putText(frame, text, (x, y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
