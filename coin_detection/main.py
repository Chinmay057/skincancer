"""
Coin-Guided Lesion Measurement System with Magnetic Lasso
Main application entry point with dual-mode operation:
  - LIVE MODE: Real-time camera with coin detection
  - ANNOTATION MODE: Post-capture magnetic lasso tracing
"""

import cv2
import json
import os
from datetime import datetime
from enum import Enum

# Import all components
from config import WINDOW_NAME, COIN_CIRCLE, KEYS, ANNOTATION_MODE
from ui.coin_selector import select_coin
from ui.overlay_manager import OverlayManager
from ui.interaction_handler import InteractionHandler
from ui.shape_tool_manager import ShapeToolManager
from ui.annotation_overlay import AnnotationOverlay
from camera.camera_manager import CameraManager
from camera.quality_checker import QualityChecker
from measurement.coin_detector import CoinDetector
from measurement.lesion_calculator import LesionCalculator
from validation.safety_gates import SafetyGates


class AppMode(Enum):
    """Application modes"""
    LIVE = "live"
    ANNOTATION = "annotation"


class LesionMeasurementApp:
    def __init__(self):
        self.selected_coin = None
        self.camera = None
        self.overlay_manager = None
        self.interaction_handler = None
        self.coin_detector = None
        self.lesion_calculator = None
        self.quality_checker = None
        self.safety_gates = None
        
        # Annotation mode components
        self.shape_tool_manager = None
        self.annotation_overlay = None
        self.captured_frame = None
        self.locked_mm_per_pixel = None
        
        # Application state
        self.mode = AppMode.LIVE
        self.running = False
        self.frame_width = 0
        self.frame_height = 0
    
    def run(self):
        """Main application workflow"""
        print("=" * 60)
        print("Coin-Guided Lesion Measurement System")
        print("with Magnetic Lasso Tool")
        print("=" * 60)
        
        # Step 1: Coin Selection
        print("\n[Step 1] Select reference coin...")
        self.selected_coin = select_coin()
        
        if self.selected_coin is None:
            print("Coin selection cancelled. Exiting.")
            return
        
        print(f"Selected: {self.selected_coin['name']} ({self.selected_coin['diameter_mm']}mm)")
        
        # Step 2: Initialize Camera
        print("\n[Step 2] Initializing camera...")
        self.camera = CameraManager()
        
        if not self.camera.initialize():
            print("Failed to initialize camera. Exiting.")
            return
        
        self.frame_width, self.frame_height = self.camera.get_frame_dimensions()
        print(f"Camera ready: {self.frame_width}x{self.frame_height}")
        
        # Step 3: Initialize Components
        print("\n[Step 3] Initializing measurement system...")
        self._initialize_components()
        
        # Step 4: Run Main Loop
        print("\n[Step 4] Starting measurement interface...")
        print("\nLIVE MODE Instructions:")
        print("  - Place coin fully inside the yellow circle")
        print("  - Keep camera ~10cm from skin surface")
        print("  - Press 'C' or SPACE to capture and enter annotation mode")
        print("  - Press 'Q' to quit")
        print("\n" + "=" * 60)
        
        self._main_loop()
        
        # Cleanup
        self.camera.release()
        cv2.destroyAllWindows()
        print("\nApplication closed.")
    
    def _initialize_components(self):
        """Initialize all system components"""
        # UI components
        self.overlay_manager = OverlayManager(self.frame_width, self.frame_height)
        self.interaction_handler = InteractionHandler(
            self.frame_width, self.frame_height,
            COIN_CIRCLE["center_x"], COIN_CIRCLE["center_y"], COIN_CIRCLE["radius"]
        )
        
        # Measurement components
        self.coin_detector = CoinDetector(
            self.selected_coin["diameter_mm"],
            COIN_CIRCLE["center_x"], COIN_CIRCLE["center_y"], COIN_CIRCLE["radius"]
        )
        self.lesion_calculator = LesionCalculator()
        
        # Validation components
        self.quality_checker = QualityChecker()
        self.safety_gates = SafetyGates()
        
        # Annotation overlay
        self.annotation_overlay = AnnotationOverlay(self.frame_width, self.frame_height)
        
        # Set up mouse callback
        cv2.namedWindow(WINDOW_NAME)
        cv2.setMouseCallback(WINDOW_NAME, self._mouse_callback)
    
    def _main_loop(self):
        """Main application loop"""
        self.running = True
        
        while self.running:
            if self.mode == AppMode.LIVE:
                self._live_mode_loop()
            else:  # ANNOTATION mode
                self._annotation_mode_loop()
    
    def _live_mode_loop(self):
        """Live camera mode loop"""
        # Capture frame
        ret, frame = self.camera.read_frame()
        
        if not ret:
            print("Failed to read frame")
            self.running = False
            return
        
        # Create display frame
        display_frame = frame.copy()
        
        # Detect coin
        coin_detection = self.coin_detector.detect_coin(frame)
        
        # Check image quality
        quality_report = self.quality_checker.get_quality_report(frame)
        
        # Get lesion box parameters (optional in live mode)
        box_x, box_y, box_w, box_h = self.interaction_handler.get_box_params()
        is_overlap = self.interaction_handler.is_overlapping()
        
        # Calculate lesion measurements
        if coin_detection["detected"]:
            self.lesion_calculator.set_scale_factor(coin_detection["mm_per_pixel"])
            # Update interaction handler with scale factor for distance constraint
            self.interaction_handler.update_scale_factor(coin_detection["mm_per_pixel"])
            lesion_measurements = self.lesion_calculator.calculate_dimensions(box_w, box_h)
        else:
            lesion_measurements = {"width_mm": 0, "height_mm": 0, "area_mm2": 0}
        
        # Check safety gates
        gate_results = self.safety_gates.check_all_gates(
            coin_detection, quality_report, is_overlap
        )
        
        # Draw overlays
        self._draw_live_overlays(display_frame, coin_detection, lesion_measurements,
                          gate_results, quality_report, box_x, box_y, box_w, box_h, is_overlap)
        
        # Draw capture button
        self._draw_capture_button(display_frame, gate_results["passed"])
        
        # Display frame
        cv2.imshow(WINDOW_NAME, display_frame)
        
        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        if key == KEYS["quit"]:
            self.running = False
        
        elif key == KEYS["capture"] or key == KEYS["space"]:
            if gate_results["passed"]:
                self._enter_annotation_mode(frame, coin_detection)
            else:
                print("\n❌ Cannot capture - safety gates not passed")
        
        elif key == KEYS["reset"]:
            self.interaction_handler.reset_box()
            print("Lesion box reset")
        
        elif key == KEYS["help"]:
            self._show_help()
    
    
    def _annotation_mode_loop(self):
        """Annotation mode loop"""
        # Display captured frame with shape tool overlays
        display_frame = self.captured_frame.copy()
        
        # Get tool state
        tool_state = self.shape_tool_manager.get_state()
        
        # Draw shape tool preview
        self.shape_tool_manager.draw_preview(display_frame)
        
        # Draw shape tool selector
        tool_list = self.shape_tool_manager.get_tool_list()
        active_tool_type = self.shape_tool_manager.get_active_tool_type()
        self.annotation_overlay.draw_shape_tool_selector(
            display_frame, tool_list, active_tool_type
        )
        
        # If shape is complete, show metrics
        if tool_state["is_finalized"]:
            mask = self.shape_tool_manager.get_mask()
            if mask is not None:
                # Calculate and display advanced metrics
                metrics = self.lesion_calculator.calculate_advanced_metrics(mask)
                self.annotation_overlay.draw_advanced_metrics_panel(display_frame, metrics)
        
        # Draw toolbar
        self.annotation_overlay.draw_annotation_toolbar(display_frame, tool_state)
        
        # Display frame
        cv2.imshow(WINDOW_NAME, display_frame)
        
        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        if key == KEYS["quit"]:
            self.running = False
        
        elif key == KEYS["undo"]:
            if self.shape_tool_manager.undo_last_action():
                print("Undid last action")
        
        elif key == KEYS["reset"]:
            self.shape_tool_manager.reset_active_tool()
            print("Shape reset")
        
        elif key == KEYS["save"]:
            if tool_state["is_finalized"]:
                self._save_annotation_measurement()
            else:
                print("❌ Complete shape before saving")
        
        # Tool selection shortcuts
        elif key == KEYS["tool_1"]:
            self.shape_tool_manager.set_active_tool("rectangle")
            print("Switched to Rectangle tool")
        
        elif key == KEYS["tool_2"]:
            self.shape_tool_manager.set_active_tool("ellipse")
            print("Switched to Ellipse tool")
        
        elif key == KEYS["tool_3"]:
            self.shape_tool_manager.set_active_tool("polygon")
            print("Switched to Polygon tool")
        
        elif key == KEYS["tool_4"]:
            self.shape_tool_manager.set_active_tool("freehand")
            print("Switched to Freehand tool")
        
        elif key == KEYS["tool_5"]:
            self.shape_tool_manager.set_active_tool("magnetic_lasso")
            print("Switched to Magnetic Lasso tool")
    
    def _mouse_callback(self, event, x, y, flags, param):
        """Handle mouse events for both modes"""
        if self.mode == AppMode.LIVE:
            # Pass to interaction handler for lesion box
            self.interaction_handler.mouse_callback(event, x, y, flags, param)
        
        else:  # ANNOTATION mode
            if event == cv2.EVENT_LBUTTONDOWN:
                self.shape_tool_manager.handle_mouse_down(x, y)
            
            elif event == cv2.EVENT_LBUTTONUP:
                self.shape_tool_manager.handle_mouse_up(x, y)
            
            elif event == cv2.EVENT_MOUSEMOVE:
                self.shape_tool_manager.handle_mouse_move(x, y)
    
    def _enter_annotation_mode(self, frame, coin_detection):
        """Switch from live mode to annotation mode"""
        print("\n" + "=" * 60)
        print("ANNOTATION MODE - Shape Tools")
        print("=" * 60)
        print("Instructions:")
        print("  - Use 1-5 to select shape tool:")
        print("    1: Rectangle  2: Ellipse  3: Polygon")
        print("    4: Freehand   5: Magnetic Lasso (default)")
        print("  - Draw your shape using the selected tool")
        print("  - U: Undo (for polygon/lasso)")
        print("  - S: Save measurement (after completing shape)")
        print("  - R: Reset and start over")
        print("  - Q: Quit")
        print("=" * 60 + "\n")
        
        # Capture and freeze frame
        self.captured_frame = frame.copy()
        
        # Lock scale factor
        self.locked_mm_per_pixel = coin_detection["mm_per_pixel"]
        self.lesion_calculator.set_scale_factor(self.locked_mm_per_pixel)
        
        # Initialize shape tool manager
        default_tool = ANNOTATION_MODE.get("default_tool", "magnetic_lasso")
        self.shape_tool_manager = ShapeToolManager(self.captured_frame, default_tool)
        
        print(f"Active tool: {self.shape_tool_manager.get_active_tool_name()}")
        
        # Switch mode
        self.mode = AppMode.ANNOTATION
    
    def _draw_live_overlays(self, frame, coin_detection, lesion_measurements, 
                       gate_results, quality_report, box_x, box_y, box_w, box_h, is_overlap):
        """Draw all overlays for live mode"""
        # Draw coin circle
        detected_coin = None
        if coin_detection["detected"]:
            detected_coin = (coin_detection["x"], coin_detection["y"], coin_detection["radius"])
        
        self.overlay_manager.draw_coin_circle(frame, detected_coin=detected_coin)
        
        # Draw lesion box (optional guide)
        self.overlay_manager.draw_lesion_box(frame, box_x, box_y, box_w, box_h, is_overlap)
        
        # Draw metrics panel
        metrics_data = {
            "coin_detected": coin_detection["detected"],
            "coin_diameter_px": coin_detection.get("diameter_pixels", 0),
            "mm_per_pixel": coin_detection.get("mm_per_pixel", 0),
            "lesion_width_mm": lesion_measurements["width_mm"],
            "lesion_height_mm": lesion_measurements["height_mm"],
            "lesion_area_mm2": lesion_measurements["area_mm2"]
        }
        self.overlay_manager.draw_metrics_panel(frame, metrics_data)
        
        # Draw warnings and failures
        all_warnings = gate_results["warnings"] + gate_results["failures"]
        self.overlay_manager.draw_warnings(frame, all_warnings)
        
        # Draw focus indicator
        blur_score = quality_report.get("overall_blur_score", 0)
        self.overlay_manager.draw_focus_indicator(frame, blur_score)
    
    def _draw_capture_button(self, frame, can_capture):
        """Draw capture button in live mode"""
        button_x = self.frame_width // 2 - 100
        button_y = self.frame_height - 60
        button_w = 200
        button_h = 40
        
        # Button color based on state
        if can_capture:
            color = (0, 255, 0)  # Green
            text = "CAPTURE (C)"
        else:
            color = (100, 100, 100)  # Gray
            text = "Not Ready"
        
        # Draw button
        cv2.rectangle(frame, (button_x, button_y), 
                     (button_x + button_w, button_y + button_h),
                     color, -1)
        cv2.rectangle(frame, (button_x, button_y), 
                     (button_x + button_w, button_y + button_h),
                     (255, 255, 255), 2)
        
        # Draw text
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        text_x = button_x + (button_w - text_size[0]) // 2
        text_y = button_y + (button_h + text_size[1]) // 2
        
        cv2.putText(frame, text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    
    
    def _save_annotation_measurement(self):
        """Save measurement from annotation mode"""
        mask = self.shape_tool_manager.get_mask()
        
        if mask is None:
            print("❌ No mask available")
            return
        
        # Calculate advanced metrics
        metrics = self.lesion_calculator.calculate_advanced_metrics(mask)
        
        # Get tool info
        tool_state = self.shape_tool_manager.get_state()
        tool_name = tool_state.get("tool_name", "Unknown")
        
        # Create measurement data
        measurement_data = {
            "coin": {
                "type": self.selected_coin["name"],
                "diameter_mm": self.selected_coin["diameter_mm"],
                "mm_per_pixel": self.locked_mm_per_pixel
            },
            "lesion": {
                "area_mm2": metrics["area_mm2"],
                "area_cm2": metrics["area_cm2"],
                "max_diameter_mm": metrics["max_diameter_mm"],
                "min_diameter_mm": metrics["min_diameter_mm"],
                "perimeter_mm": metrics["perimeter_mm"],
                "asymmetry_index": metrics["asymmetry_index"]
            },
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "method": tool_name.lower().replace(" ", "_"),
                "tool_type": self.shape_tool_manager.get_active_tool_type()
            }
        }
        
        # Save
        self._save_measurement(measurement_data, self.captured_frame, mask)
        
        # Print summary
        print("\n✅ Measurement saved!")
        print(f"Tool used: {tool_name}")
        print(self.lesion_calculator.get_advanced_summary(metrics))
    
    def _save_measurement(self, data, frame, mask=None):
        """Save measurement data and image"""
        # Create output directory
        output_dir = "measurements"
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON data
        json_path = os.path.join(output_dir, f"measurement_{timestamp}.json")
        with open(json_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Save image with overlay
        if mask is not None:
            # Draw mask on frame
            overlay_frame = frame.copy()
            self.annotation_overlay.draw_polygon_fill(overlay_frame, mask)
            image_path = os.path.join(output_dir, f"measurement_{timestamp}.png")
            cv2.imwrite(image_path, overlay_frame)
        else:
            image_path = os.path.join(output_dir, f"measurement_{timestamp}.png")
            cv2.imwrite(image_path, frame)
        
        # Save mask separately
        if mask is not None:
            mask_path = os.path.join(output_dir, f"mask_{timestamp}.png")
            cv2.imwrite(mask_path, mask)
        
        print(f"\nSaved to:")
        print(f"   Data: {json_path}")
        print(f"   Image: {image_path}")
        if mask is not None:
            print(f"   Mask: {mask_path}")
    
    def _show_help(self):
        """Display help information"""
        if self.mode == AppMode.LIVE:
            print("\n" + "=" * 60)
            print("HELP - LIVE MODE")
            print("=" * 60)
            print("  C - Capture image and enter annotation mode")
            print("  Q - Quit application")
            print("  R - Reset lesion box")
            print("  H - Show this help")
            print("=" * 60 + "\n")
        else:
            print("\n" + "=" * 60)
            print("HELP - ANNOTATION MODE")
            print("=" * 60)
            print("  1-5 - Switch shape tool")
            print("  Click - Add point / Draw shape")
            print("  U - Undo last action (polygon/lasso)")
            print("  S - Save measurement (after completing shape)")
            print("  R - Reset shape")
            print("  Q - Quit")
            print("=" * 60 + "\n")


def main():
    """Application entry point"""
    app = LesionMeasurementApp()
    app.run()


if __name__ == "__main__":
    main()
