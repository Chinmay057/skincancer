"""
Vercel Serverless Function for Skin Cancer Prediction
Endpoint: /api/predict
"""
from http.server import BaseHTTPRequestHandler
import json
import numpy as np
import cv2
import sys
import os
import traceback
from io import BytesIO
import base64

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from _utils.model_loader import load_all_models
from _utils.services.image_utils import read_image
from _utils.services.risk_fusion import fitzpatrick_weight, calculate_final_risk
from _utils.utils.preprocess import preprocess_image
from _utils.services.gradcam import generate_heatmap
from _utils.services.abcd_visualizer import generate_all_visualizations
from _utils.coin_detection.measurement.coin_detector import CoinDetector
from _utils.coin_detection.config import COIN_DATABASE, COIN_CIRCLE
from _utils.coin_detection.measurement.lesion_calculator import LesionCalculator


class handler(BaseHTTPRequestHandler):
    """Vercel serverless function handler"""
    
    def do_POST(self):
        """Handle POST requests to /api/predict"""
        try:
            # Parse multipart form data
            content_type = self.headers.get('Content-Type', '')
            if 'multipart/form-data' not in content_type:
                self.send_error(400, "Content-Type must be multipart/form-data")
                return
            
            # Get boundary
            boundary = content_type.split('boundary=')[1].encode()
            
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            # Parse multipart data
            form_data = self.parse_multipart(body, boundary)
            
            # Extract form fields
            lesion_bytes = form_data.get('lesion_image')
            skin_bytes = form_data.get('skin_image')
            
            age = int(form_data.get('age', 0))
            gender = int(form_data.get('gender', 0))
            bmi = float(form_data.get('bmi', 0))
            smoking = int(form_data.get('smoking', 0))
            genetic_risk = int(form_data.get('genetic_risk', 0))
            physical_activity = float(form_data.get('physical_activity', 0))
            alcohol_intake = float(form_data.get('alcohol_intake', 0))
            cancer_history = int(form_data.get('cancer_history', 0))
            coin_type = form_data.get('coin_type')
            roi_x = form_data.get('roi_x')
            roi_y = form_data.get('roi_y')
            roi_w = form_data.get('roi_w')
            roi_h = form_data.get('roi_h')
            
            # Convert ROI to int if provided
            if roi_x: roi_x = int(roi_x)
            if roi_y: roi_y = int(roi_y)
            if roi_w: roi_w = int(roi_w)
            if roi_h: roi_h = int(roi_h)
            
            print(f"DEBUG: Received request - age={age}, coin_type={coin_type}")
            
            # Load models (cached after first load)
            print("Loading models...")
            ham_model, fitz_model, tabular_model = load_all_models()
            print("Models loaded successfully")
            
            # Process lesion image
            if not lesion_bytes:
                self.send_json_response({"error": "Missing lesion_image"}, 400)
                return
            
            lesion = read_image(lesion_bytes)
            
            # Resize to standard resolution
            if lesion.shape[1] != 1280 or lesion.shape[0] != 720:
                print(f"Resizing lesion from {lesion.shape[1]}x{lesion.shape[0]} to 1280x720")
                lesion = cv2.resize(lesion, (1280, 720))
            
            # Coin detection
            coin_result = None
            lesion_bgr = cv2.cvtColor(lesion, cv2.COLOR_RGB2BGR)
            
            if coin_type and coin_type in COIN_DATABASE:
                print(f"Attempting coin detection for {coin_type}")
                try:
                    detector = CoinDetector(
                        coin_diameter_mm=COIN_DATABASE[coin_type]["diameter_mm"],
                        reference_circle_x=COIN_CIRCLE["center_x"],
                        reference_circle_y=COIN_CIRCLE["center_y"],
                        reference_circle_r=COIN_CIRCLE["radius"]
                    )
                    
                    h, w = lesion_bgr.shape[:2]
                    detection = detector.detect_coin(lesion_bgr, roi=(0, 0, w, h))
                    
                    if detection["detected"]:
                        coin_result = {
                            "detected": True,
                            "mm_per_pixel": float(detection["mm_per_pixel"]),
                            "diameter_pixels": float(detection["diameter_pixels"]),
                            "coin_name": coin_type,
                            "warnings": detection["warnings"]
                        }
                    else:
                        coin_result = {"detected": False, "warnings": detection["warnings"]}
                        print(f"Coin detection failed: {detection['warnings']}")
                except Exception as e:
                    print(f"Coin detection error: {e}")
                    coin_result = {"detected": False, "error": str(e)}
            
            # HAM10000 prediction
            lesion_input = preprocess_image(lesion)
            preds = ham_model.predict(lesion_input)[0]
            print(f"HAM10000 predictions: {preds}")
            
            # Calculate malignant risk
            malignant_risk = preds[0] + preds[1] + preds[4]  # akiec + bcc + mel
            p_img = float(malignant_risk)
            
            # Fitzpatrick prediction
            if not skin_bytes:
                self.send_json_response({"error": "Missing skin_image"}, 400)
                return
            
            skin = read_image(skin_bytes)
            skin_input = preprocess_image(skin)
            fitz_pred = fitz_model.predict(skin_input)
            fitz_class = int(np.argmax(fitz_pred) + 1)
            f_norm = fitzpatrick_weight(fitz_class)
            
            # Tabular prediction
            tabular_input = np.array([[age, gender, bmi, smoking, genetic_risk,
                                       physical_activity, alcohol_intake, cancer_history]])
            p_tab = float(tabular_model.predict_proba(tabular_input)[0][1])
            
            # Final risk
            final_risk = calculate_final_risk(p_img, p_tab, f_norm)
            print(f"Risk scores - img={p_img:.3f}, tab={p_tab:.3f}, final={final_risk:.3f}")
            
            category = (
                "Low Risk" if final_risk < 0.3 else
                "Moderate Risk" if final_risk < 0.6 else
                "High Risk" if final_risk < 0.8 else
                "Critical Risk"
            )
            
            classes = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
            class_probs = {cls: float(prob) for cls, prob in zip(classes, preds)}
            
            # Lesion measurement
            lesion_measurements = self.measure_lesion(
                lesion_bgr, coin_result, roi_x, roi_y, roi_w, roi_h
            )
            
            # Grad-CAM
            heatmap_base64 = None
            try:
                gradcam_idx = None
                if malignant_risk > 0.2:
                    mal_indices = [0, 1, 4]
                    mal_probs = [preds[i] for i in mal_indices]
                    max_mal_sub_idx = np.argmax(mal_probs)
                    gradcam_idx = mal_indices[max_mal_sub_idx]
                else:
                    gradcam_idx = int(np.argmax(preds))
                
                heatmap_base64 = generate_heatmap(ham_model, lesion_input, pred_index=gradcam_idx)
            except Exception as e:
                print(f"Grad-CAM error: {e}")
            
            # Response
            response = {
                "heatmap": heatmap_base64,
                "image_risk": round(p_img, 3),
                "clinical_risk": round(p_tab, 3),
                "skin_type_modifier": round(f_norm, 3),
                "final_risk_percentage": round(final_risk * 100, 2),
                "risk_category": category,
                "class_probabilities": class_probs,
                "coin_analysis": coin_result,
                "lesion_analysis": lesion_measurements,
                "message": "This is a risk assessment tool, not a medical diagnosis."
            }
            
            self.send_json_response(response, 200)
            
        except Exception as e:
            print(f"CRITICAL ERROR: {e}")
            traceback.print_exc()
            self.send_json_response({"error": f"Internal error: {str(e)}"}, 500)
    
    def measure_lesion(self, lesion_bgr, coin_result, roi_x, roi_y, roi_w, roi_h):
        """Perform lesion measurement and ABCD analysis"""
        try:
            calculator = LesionCalculator()
            
            # Set scale if coin detected
            if coin_result and coin_result.get("detected"):
                calculator.set_scale_factor(coin_result["mm_per_pixel"])
            
            # GrabCut segmentation
            scale_percent = 50
            width = int(lesion_bgr.shape[1] * scale_percent / 100)
            height = int(lesion_bgr.shape[0] * scale_percent / 100)
            small_img = cv2.resize(lesion_bgr, (width, height), interpolation=cv2.INTER_AREA)
            
            mask = np.zeros(small_img.shape[:2], np.uint8)
            
            # ROI selection
            if roi_x is not None and roi_w is not None:
                sx = int(roi_x * scale_percent / 100)
                sy = int(roi_y * scale_percent / 100)
                sw = int(roi_w * scale_percent / 100)
                sh = int(roi_h * scale_percent / 100)
                sx = max(0, sx); sy = max(0, sy)
                sw = min(width - sx, sw); sh = min(height - sy, sh)
                rect = (sx, sy, sw, sh)
            else:
                margin_x = int(width * 0.30)
                margin_y = int(height * 0.30)
                rect = (margin_x, margin_y, width - 2*margin_x, height - 2*margin_y)
            
            # GrabCut
            bgdModel = np.zeros((1, 65), np.float64)
            fgdModel = np.zeros((1, 65), np.float64)
            cv2.grabCut(small_img, mask, rect, bgdModel, fgdModel, 10, cv2.GC_INIT_WITH_RECT)
            
            mask2 = np.where((mask == 1) | (mask == 3), 1, 0).astype('uint8')
            
            # Morphological operations
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            mask2 = cv2.morphologyEx(mask2, cv2.MORPH_CLOSE, kernel, iterations=2)
            mask2 = cv2.morphologyEx(mask2, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Fill holes
            contours_temp, _ = cv2.findContours(mask2.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours_temp:
                largest_contour = max(contours_temp, key=cv2.contourArea)
                mask2 = np.zeros_like(mask2)
                cv2.drawContours(mask2, [largest_contour], -1, 1, -1)
            
            # Check inversion
            roi_center_x, roi_center_y = rect[0] + rect[2]//2, rect[1] + rect[3]//2
            if mask2[roi_center_y, roi_center_x] == 0:
                mask2 = 1 - mask2
            
            # Upscale
            final_mask = cv2.resize(mask2, (lesion_bgr.shape[1], lesion_bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
            binary = final_mask * 255
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return None
            
            contours = [c for c in contours if cv2.contourArea(c) > 100]
            if not contours:
                return None
            
            lesion_contour = max(contours, key=cv2.contourArea)
            
            # Validate area percentage
            contour_area = cv2.contourArea(lesion_contour)
            total_area = lesion_bgr.shape[0] * lesion_bgr.shape[1]
            area_percentage = (contour_area / total_area) * 100
            
            if area_percentage > 60:
                print(f"Lesion covers {area_percentage:.1f}% - rejecting")
                return None
            
            # Create mask
            lesion_mask = np.zeros_like(binary)
            cv2.drawContours(lesion_mask, [lesion_contour], -1, 255, -1)
            
            # Calculate metrics
            metrics = calculator.calculate_advanced_metrics(lesion_mask, image=lesion_bgr)
            
            # Build response
            has_scale = coin_result and coin_result.get("detected", False)
            
            result = {
                "found": True,
                "has_scale": has_scale,
                "abcd": {
                    "asymmetry": round(float(metrics.get("asymmetry_index", 0)), 3),
                    "border": round(float(metrics.get("border_irregularity", 0)), 3),
                    "color": round(float(metrics.get("color_variation", 0)), 3),
                    "diameter": round(float(metrics.get("max_diameter_mm", 0)), 1) if has_scale else 0
                }
            }
            
            if has_scale:
                result["width_mm"] = round(float(metrics.get("min_diameter_mm", 0)), 1)
                result["height_mm"] = round(float(metrics.get("max_diameter_mm", 0)), 1)
                result["area_mm2"] = round(float(metrics.get("area_mm2", 0)), 1)
            
            # Generate images
            _, buffer = cv2.imencode('.png', lesion_mask)
            result["mask_image"] = "data:image/png;base64," + base64.b64encode(buffer).decode('utf-8')
            
            # Annotated image
            annotated_img = lesion_bgr.copy()
            cv2.drawContours(annotated_img, [lesion_contour], -1, (0, 255, 0), 2)
            x, y, w, h = cv2.boundingRect(lesion_contour)
            cv2.rectangle(annotated_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            if has_scale:
                text = f"{result['width_mm']}mm x {result['height_mm']}mm"
                cv2.putText(annotated_img, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)
            
            _, buffer_ann = cv2.imencode('.jpg', annotated_img)
            result["annotated_image"] = "data:image/jpeg;base64," + base64.b64encode(buffer_ann).decode('utf-8')
            
            # ABCD visualizations
            try:
                abcd_viz = generate_all_visualizations(lesion_mask, lesion_bgr, metrics)
                result["abcd_visualizations"] = {
                    "asymmetry_image": abcd_viz.get("asymmetry_image"),
                    "diameter_image": abcd_viz.get("diameter_image"),
                    "composite_image": abcd_viz.get("composite_image")
                }
                result["abcd_percentages"] = abcd_viz.get("percentages", {})
            except Exception as e:
                print(f"ABCD viz error: {e}")
            
            return result
            
        except Exception as e:
            print(f"Lesion measurement error: {e}")
            traceback.print_exc()
            return None
    
    def parse_multipart(self, body, boundary):
        """Parse multipart/form-data"""
        parts = body.split(b'--' + boundary)
        form_data = {}
        
        for part in parts[1:-1]:  # Skip first empty and last closing
            if not part.strip():
                continue
            
            # Split headers and content
            try:
                header_end = part.find(b'\r\n\r\n')
                if header_end == -1:
                    continue
                
                headers = part[:header_end].decode('utf-8', errors='ignore')
                content = part[header_end + 4:].rstrip(b'\r\n')
                
                # Extract field name
                name_match = headers.split('name="')
                if len(name_match) < 2:
                    continue
                
                field_name = name_match[1].split('"')[0]
                
                # Check if it's a file
                if 'filename=' in headers:
                    # Binary file data
                    form_data[field_name] = content
                else:
                    # Text field
                    form_data[field_name] = content.decode('utf-8', errors='ignore')
            except Exception as e:
                print(f"Error parsing part: {e}")
                continue
        
        return form_data
    
    def send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        response = json.dumps(data)
        self.wfile.write(response.encode())
    
    def do_OPTIONS(self):
        """Handle OPTIONS for CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
