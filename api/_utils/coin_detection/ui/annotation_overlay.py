"""
Annotation Overlay - Visual overlays for annotation mode
Draws lasso path, anchor points, polygon fill, and metrics
"""

import cv2
import numpy as np


class AnnotationOverlay:
    def __init__(self, frame_width, frame_height):
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        # Colors (BGR format)
        self.path_color = (255, 255, 0)  # Cyan
        self.anchor_color = (255, 255, 255)  # White
        self.fill_color = (0, 255, 0)  # Green
        self.fill_alpha = 0.3
        self.path_thickness = 2
        self.anchor_radius = 5
    
    def draw_lasso_path(self, frame, path_points, anchor_points, is_closed=False):
        """
        Draw the lasso path and anchor points
        
        Args:
            frame: Frame to draw on
            path_points: List of (x, y) points in the path
            anchor_points: List of (x, y) anchor points
            is_closed: Whether polygon is closed
        """
        # Draw path
        if len(path_points) > 1:
            pts = np.array(path_points, dtype=np.int32)
            cv2.polylines(frame, [pts], isClosed=is_closed, 
                         color=self.path_color, thickness=self.path_thickness)
        
        # Draw anchor points
        for x, y in anchor_points:
            cv2.circle(frame, (int(x), int(y)), self.anchor_radius, 
                      self.anchor_color, -1)
            # Draw outline
            cv2.circle(frame, (int(x), int(y)), self.anchor_radius + 1, 
                      (0, 0, 0), 1)
    
    def draw_polygon_fill(self, frame, mask):
        """
        Draw semi-transparent fill for closed polygon
        
        Args:
            frame: Frame to draw on
            mask: Binary mask of polygon
        """
        if mask is None:
            return
        
        # Create colored overlay
        overlay = frame.copy()
        overlay[mask > 0] = self.fill_color
        
        # Blend with original
        cv2.addWeighted(overlay, self.fill_alpha, frame, 1 - self.fill_alpha, 0, frame)
    
    def draw_advanced_metrics_panel(self, frame, metrics):
        """
        Draw advanced metrics panel
        
        Args:
            frame: Frame to draw on
            metrics: Dictionary of advanced metrics
        """
        # Panel position (right side)
        panel_x = self.frame_width - 350
        panel_y = 50
        panel_width = 330
        panel_height = 220
        
        # Draw panel background
        cv2.rectangle(frame, (panel_x, panel_y), 
                     (panel_x + panel_width, panel_y + panel_height),
                     (40, 40, 40), -1)
        cv2.rectangle(frame, (panel_x, panel_y), 
                     (panel_x + panel_width, panel_y + panel_height),
                     (255, 255, 255), 2)
        
        # Title
        cv2.putText(frame, "ADVANCED METRICS", (panel_x + 15, panel_y + 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Metrics
        y_offset = panel_y + 60
        line_spacing = 28
        
        area_mm2 = metrics.get("area_mm2", 0)
        area_cm2 = metrics.get("area_cm2", 0)
        max_dia = metrics.get("max_diameter_mm", 0)
        min_dia = metrics.get("min_diameter_mm", 0)
        perimeter = metrics.get("perimeter_mm", 0)
        asymmetry = metrics.get("asymmetry_index", 0)
        
        cv2.putText(frame, f"Area: {area_mm2:.2f} mm²", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (0, 255, 0), 1)
        y_offset += line_spacing
        
        cv2.putText(frame, f"      ({area_cm2:.3f} cm²)", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (200, 200, 200), 1)
        y_offset += line_spacing
        
        cv2.putText(frame, f"Max Diameter: {max_dia:.2f} mm", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (0, 255, 0), 1)
        y_offset += line_spacing
        
        cv2.putText(frame, f"Min Diameter: {min_dia:.2f} mm", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (0, 255, 0), 1)
        y_offset += line_spacing
        
        cv2.putText(frame, f"Perimeter: {perimeter:.2f} mm", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (0, 255, 0), 1)
        y_offset += line_spacing
        
        cv2.putText(frame, f"Asymmetry: {asymmetry:.3f}", 
                   (panel_x + 15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (0, 255, 255), 1)
    
    def draw_annotation_toolbar(self, frame, tool_state):
        """
        Draw toolbar with tool controls
        
        Args:
            frame: Frame to draw on
            tool_state: Dictionary with tool state info
        """
        # Toolbar position (bottom)
        toolbar_y = self.frame_height - 80
        toolbar_height = 70
        
        # Draw toolbar background
        cv2.rectangle(frame, (0, toolbar_y), 
                     (self.frame_width, self.frame_height),
                     (50, 50, 50), -1)
        
        # Get tool-specific instructions
        tool_name = tool_state.get("tool_name", "Unknown")
        is_finalized = tool_state.get("is_finalized", False)
        can_undo = tool_state.get("can_undo", False)
        
        # Instructions
        instructions = []
        
        if not is_finalized:
            if tool_name in ["Rectangle", "Ellipse", "Freehand"]:
                instructions.append("Click & Drag: Draw")
            elif tool_name in ["Polygon", "Magnetic Lasso"]:
                instructions.append("Click: Add point")
                if can_undo:
                    instructions.append("U: Undo")
        else:
            instructions.append("S: Save measurement")
            instructions.append("R: Reset")
        
        instructions.append("1-5: Switch tool")
        instructions.append("Q: Quit")
        
        # Draw instructions
        x_offset = 20
        for instruction in instructions:
            cv2.putText(frame, instruction, (x_offset, toolbar_y + 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            x_offset += 180
        
        # Status
        if is_finalized:
            status = f"{tool_name} complete - Ready to save"
            color = (0, 255, 0)
        else:
            status = f"Drawing with {tool_name}..."
            color = (0, 255, 255)
        
        cv2.putText(frame, status, (20, toolbar_y + 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    def draw_edge_strength_slider(self, frame, strength_value):
        """
        Draw edge strength adjustment slider
        
        Args:
            frame: Frame to draw on
            strength_value: Current strength (0.0-1.0)
        """
        # Slider position (top right)
        slider_x = self.frame_width - 250
        slider_y = 20
        slider_width = 200
        slider_height = 20
        
        # Label
        cv2.putText(frame, "Edge Strength:", (slider_x, slider_y - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Slider background
        cv2.rectangle(frame, (slider_x, slider_y), 
                     (slider_x + slider_width, slider_y + slider_height),
                     (100, 100, 100), -1)
        
        # Filled portion
        fill_width = int(slider_width * strength_value)
        cv2.rectangle(frame, (slider_x, slider_y), 
                     (slider_x + fill_width, slider_y + slider_height),
                     (0, 255, 255), -1)
        
        # Border
        cv2.rectangle(frame, (slider_x, slider_y), 
                     (slider_x + slider_width, slider_y + slider_height),
                     (255, 255, 255), 1)
        
        # Value text
        cv2.putText(frame, f"{strength_value:.2f}", 
                   (slider_x + slider_width + 10, slider_y + 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    def draw_zoom_window(self, frame, cursor_x, cursor_y, zoom_factor=2.0, window_size=150):
        """
        Draw picture-in-picture zoom window
        
        Args:
            frame: Frame to draw on
            cursor_x, cursor_y: Cursor position to zoom around
            zoom_factor: Magnification factor
            window_size: Size of zoom window
        """
        # Zoom window position (top left)
        zoom_x = 20
        zoom_y = 20
        
        # Calculate source region
        src_size = int(window_size / zoom_factor)
        src_x1 = max(0, cursor_x - src_size // 2)
        src_y1 = max(0, cursor_y - src_size // 2)
        src_x2 = min(self.frame_width, src_x1 + src_size)
        src_y2 = min(self.frame_height, src_y1 + src_size)
        
        # Extract and resize region
        roi = frame[src_y1:src_y2, src_x1:src_x2]
        
        if roi.size > 0:
            zoomed = cv2.resize(roi, (window_size, window_size), 
                               interpolation=cv2.INTER_LINEAR)
            
            # Draw zoom window
            frame[zoom_y:zoom_y+window_size, zoom_x:zoom_x+window_size] = zoomed
            
            # Draw border
            cv2.rectangle(frame, (zoom_x, zoom_y), 
                         (zoom_x + window_size, zoom_y + window_size),
                         (255, 255, 255), 2)
            
            # Draw crosshair at center
            center_x = zoom_x + window_size // 2
            center_y = zoom_y + window_size // 2
            cv2.line(frame, (center_x - 10, center_y), (center_x + 10, center_y),
                    (0, 255, 255), 1)
            cv2.line(frame, (center_x, center_y - 10), (center_x, center_y + 10),
                    (0, 255, 255), 1)
    
    def draw_shape_tool_selector(self, frame, tool_list, active_tool_type):
        """
        Draw shape tool selector toolbar
        
        Args:
            frame: Frame to draw on
            tool_list: List of (tool_type, tool_name) tuples
            active_tool_type: Currently active tool type
        """
        # Toolbar position (top center)
        toolbar_width = 600
        toolbar_height = 60
        toolbar_x = (self.frame_width - toolbar_width) // 2
        toolbar_y = 10
        
        # Draw toolbar background
        cv2.rectangle(frame, (toolbar_x, toolbar_y),
                     (toolbar_x + toolbar_width, toolbar_y + toolbar_height),
                     (40, 40, 40), -1)
        cv2.rectangle(frame, (toolbar_x, toolbar_y),
                     (toolbar_x + toolbar_width, toolbar_y + toolbar_height),
                     (255, 255, 255), 2)
        
        # Title
        cv2.putText(frame, "SHAPE TOOLS", (toolbar_x + 10, toolbar_y + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw tool buttons
        button_width = 100
        button_height = 25
        button_y = toolbar_y + 30
        button_spacing = 10
        start_x = toolbar_x + 10
        
        tool_colors = {
            "rectangle": (255, 0, 255),  # Magenta
            "ellipse": (255, 128, 0),    # Orange
            "polygon": (0, 255, 255),    # Yellow
            "freehand": (128, 0, 255),   # Purple
            "magnetic_lasso": (255, 255, 0)  # Cyan
        }
        
        tool_shortcuts = {
            "rectangle": "1",
            "ellipse": "2",
            "polygon": "3",
            "freehand": "4",
            "magnetic_lasso": "5"
        }
        
        for i, (tool_type, tool_name) in enumerate(tool_list):
            button_x = start_x + i * (button_width + button_spacing)
            
            # Button color based on active state
            is_active = (tool_type == active_tool_type)
            bg_color = tool_colors.get(tool_type, (100, 100, 100))
            
            if is_active:
                # Active tool - filled
                cv2.rectangle(frame, (button_x, button_y),
                            (button_x + button_width, button_y + button_height),
                            bg_color, -1)
                text_color = (0, 0, 0)
                border_color = (255, 255, 255)
                border_thickness = 2
            else:
                # Inactive tool - outline only
                cv2.rectangle(frame, (button_x, button_y),
                            (button_x + button_width, button_y + button_height),
                            (60, 60, 60), -1)
                text_color = bg_color
                border_color = bg_color
                border_thickness = 1
            
            # Draw border
            cv2.rectangle(frame, (button_x, button_y),
                        (button_x + button_width, button_y + button_height),
                        border_color, border_thickness)
            
            # Draw text with shortcut
            shortcut = tool_shortcuts.get(tool_type, "")
            display_name = tool_name if len(tool_name) <= 8 else tool_name[:7] + "."
            text = f"{shortcut}:{display_name}"
            
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.35, 1)[0]
            text_x = button_x + (button_width - text_size[0]) // 2
            text_y = button_y + (button_height + text_size[1]) // 2
            
            cv2.putText(frame, text, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, text_color, 1)
