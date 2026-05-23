from fastapi import FastAPI, UploadFile, File, Form
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import joblib
import tensorflow as tf
import sys
import os
import cv2

# Add parent directory to path to allow importing coin_detection
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from coin_detection.measurement.coin_detector import CoinDetector
from coin_detection.config import COIN_DATABASE, COIN_CIRCLE


from services.hair_removal import remove_hair
from services.image_utils import read_image
from services.risk_fusion import fitzpatrick_weight, calculate_final_risk
from utils.preprocess import preprocess_image
from services.gradcam import generate_heatmap
from services.abcd_visualizer import generate_all_visualizations

# ---------------- APP ----------------
app = FastAPI(title="Skin Cancer Risk API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- LOAD MODELS ----------------
ham_model = tf.keras.models.load_model("models/ham10000_model.keras")
fitz_model = tf.keras.models.load_model("models/fitzpatrick_model.keras")
tabular_model = joblib.load("models/tabular_model.pkl")


# ---------------- API ----------------
@app.post("/predict")
async def predict(
    lesion_image: UploadFile = File(...),
    skin_image: UploadFile = File(...),

    age: int = Form(...),
    gender: int = Form(...),
    bmi: float = Form(...),
    smoking: int = Form(...),
    genetic_risk: int = Form(...),
    physical_activity: float = Form(...),
    alcohol_intake: float = Form(...),
    cancer_history: int = Form(...),
    coin_type: str = Form(None),
    roi_x: Optional[int] = Form(None),
    roi_y: Optional[int] = Form(None),
    roi_w: Optional[int] = Form(None),
    roi_h: Optional[int] = Form(None)
):
    import traceback
    try:
        # ---- Read & preprocess lesion image ----
        # Read raw bytes first to use for both coin detection and risk analysis
        lesion_bytes = await lesion_image.read()
        print(f"DEBUG: Received lesion image size: {len(lesion_bytes)} bytes")

        if len(lesion_bytes) == 0:
             return {"error": "Empty image file received"}

        try:
            lesion = read_image(lesion_bytes)
            # Resize to standard 1280x720 resolution expected by CoinDetector config
            # This ensures coordinates (like ref circle x=250) are valid
            if lesion.shape[1] != 1280 or lesion.shape[0] != 720:
                print(f"DEBUG: Resizing lesion image from {lesion.shape[1]}x{lesion.shape[0]} to 1280x720")
                lesion = cv2.resize(lesion, (1280, 720))
        except Exception as e:
            print(f"ERROR: Failed to read image: {e}")
            return {"error": "Invalid image file. Please upload a valid image."}
        
        # ---- Coin Detection ----
        coin_result = None
        if coin_type and coin_type in COIN_DATABASE:
            print(f"DEBUG: Attempting coin detection for {coin_type}")
            try:
                # Init with config values just in case
                detector = CoinDetector(
                    coin_diameter_mm=COIN_DATABASE[coin_type]["diameter_mm"],
                    reference_circle_x=COIN_CIRCLE["center_x"],
                    reference_circle_y=COIN_CIRCLE["center_y"],
                    reference_circle_r=COIN_CIRCLE["radius"]
                )
                
                # Detect on full image (ROI = None usually checks ref circle, so we explicitly pass full image roi)
                # Actually, CoinDetector.detect_coin uses ROI to slice.
                h, w = lesion.shape[:2]
                # Start OpenCV expectation is BGR, but read_image returns RGB (from PIL)
                # COIN DETECTOR EXPECTS BGR
                lesion_bgr = cv2.cvtColor(lesion, cv2.COLOR_RGB2BGR)
                
                # We want to search the WHOLE image if it's an upload, 
                # or use the reference circle if it aligns with the UI. 
                # Safest is whole image for now to avoid resolution mismatch issues.
                # Passing roi=(0, 0, w, h)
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
                    coin_result = {
                        "detected": False,
                        "warnings": detection["warnings"]
                    }
                    print(f"DEBUG: Coin detection failed: {detection['warnings']}")
                    
            except Exception as e:
                print(f"ERROR: Coin detection error: {e}")
                traceback.print_exc()
                coin_result = {"detected": False, "error": str(e)}

        # lesion = remove_hair(lesion)
        lesion_input = preprocess_image(lesion)

        preds = ham_model.predict(lesion_input)[0] # Get array of 7 probabilities
        print(f"DEBUG: Full Model Prediction: {preds}")
        
        # HAM10000 Indices (Standard Alphabetical):
        # 0: akiec, 1: bcc, 2: bkl, 3: df, 4: mel, 5: nv, 6: vasc
        # Malignant: akiec(0) + bcc(1) + mel(4)
        # Benign: bkl(2) + df(3) + nv(5) + vasc(6)
        
        malignant_risk = preds[0] + preds[1] + preds[4]
        p_img = float(malignant_risk)

        # ---- Fitzpatrick ----
        skin = read_image(await skin_image.read())
        skin_input = preprocess_image(skin)

        fitz_pred = fitz_model.predict(skin_input)
        fitz_class = int(np.argmax(fitz_pred) + 1)
        f_norm = fitzpatrick_weight(fitz_class)

        # ---- Tabular ----
        tabular_input = np.array([[age, gender, bmi, smoking, genetic_risk,
                                   physical_activity, alcohol_intake, cancer_history]])

        p_tab = float(tabular_model.predict_proba(tabular_input)[0][1])

        # ---- Final Risk ----
        final_risk = calculate_final_risk(p_img, p_tab, f_norm)
        print(f"DEBUG: p_img={p_img:.5f} p_tab={p_tab:.5f} f_norm={f_norm:.5f} -> final={final_risk:.5f}")

        category = (
            "Low Risk" if final_risk < 0.3 else
            "Moderate Risk" if final_risk < 0.6 else
            "High Risk" if final_risk < 0.8 else
            "Critical Risk"
        )

        classes = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
        class_probs = {cls: float(prob) for cls, prob in zip(classes, preds)}

        # ---- Lesion Measurement (Automatic Estimation) ----
        lesion_measurements = None
        print(f"DEBUG: Coin detection result: {coin_result}")
        if coin_result and coin_result["detected"]:
            try:
                print("DEBUG: Attempting automatic lesion measurement WITH COIN...")
                from coin_detection.measurement.lesion_calculator import LesionCalculator
                
                calculator = LesionCalculator()
                calculator.set_scale_factor(coin_result["mm_per_pixel"])

                # 1. Advanced Segmentation: GrabCut
                # GrabCut is slower but much better at separating foreground from complex backgrounds (shadows, carpets)
                
                # Downscale for performance (GrabCut is expensive)
                scale_percent = 50 
                width = int(lesion_bgr.shape[1] * scale_percent / 100)
                height = int(lesion_bgr.shape[0] * scale_percent / 100)
                dim = (width, height)
                
                small_img = cv2.resize(lesion_bgr, dim, interpolation=cv2.INTER_AREA)
                
                # Initialize Mask
                mask = np.zeros(small_img.shape[:2], np.uint8)
                
                # Define Rectangle (Area where lesion PROBABLY is)
                if roi_x is not None and roi_w is not None and roi_y is not None and roi_h is not None:
                     # Calculate ROI on the downscaled image
                     # ROI inputs are likely relative to the displayed image on frontend, or original? 
                     # Usually frontend sends coords relative to the *original uploaded image* if we implement it right.
                     # Let's assume ROI is for the full size image 'lesion_bgr'
                     
                     sx = int(roi_x * scale_percent / 100)
                     sy = int(roi_y * scale_percent / 100)
                     sw = int(roi_w * scale_percent / 100)
                     sh = int(roi_h * scale_percent / 100)
                     
                     # Clamping
                     sx = max(0, sx); sy = max(0, sy)
                     sw = min(width - sx, sw); sh = min(height - sy, sh)
                     
                     rect = (sx, sy, sw, sh)
                     print(f"DEBUG: Using User ROI: {rect}")
                else: 
                    # Default: Exclude a border of 10% on each side
                    margin_x = int(width * 0.1)
                    margin_y = int(height * 0.1)
                    rect = (margin_x, margin_y, width - 2*margin_x, height - 2*margin_y)
                    print(f"DEBUG: Using Default ROI: {rect}")
                
                # Models used internally by OpenCV
                bgdModel = np.zeros((1, 65), np.float64)
                fgdModel = np.zeros((1, 65), np.float64)
                
                # Run GrabCut with more iterations for better results
                cv2.grabCut(small_img, mask, rect, bgdModel, fgdModel, 10, cv2.GC_INIT_WITH_RECT)
                
                # Create mask where 0 and 2 are background, 1 and 3 are foreground
                mask2 = np.where((mask == 1) | (mask == 3), 1, 0).astype('uint8')
                
                # Apply morphological operations to clean up the mask
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                mask2 = cv2.morphologyEx(mask2, cv2.MORPH_CLOSE, kernel, iterations=2)
                mask2 = cv2.morphologyEx(mask2, cv2.MORPH_OPEN, kernel, iterations=1)
                
                # Fill holes in the mask
                contours_temp, _ = cv2.findContours(mask2.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if contours_temp:
                    # Find largest contour and fill it
                    largest_contour = max(contours_temp, key=cv2.contourArea)
                    mask2 = np.zeros_like(mask2)
                    cv2.drawContours(mask2, [largest_contour], -1, 1, -1)
                
                # Check if we need to invert the mask (sometimes GrabCut gets it backwards)
                # The lesion should be inside the ROI rectangle, so check the center region
                roi_center_x, roi_center_y = rect[0] + rect[2]//2, rect[1] + rect[3]//2
                center_val = mask2[roi_center_y, roi_center_x]
                
                # If center is background (0), the mask might be inverted
                if center_val == 0:
                    print("DEBUG: Inverting mask - lesion detected as background")
                    mask2 = 1 - mask2
                
                # Upscale mask back to original size
                # Use INTER_NEAREST to keep it binary (0 or 1)
                final_mask = cv2.resize(mask2, (lesion_bgr.shape[1], lesion_bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
                
                # Convert to 0-255 format for contours
                binary = final_mask * 255
                
                # 6. Find Contours
                contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                if contours:
                    # Filter contours by area (ignore small noise)
                    min_area = 100  # Increased minimum area to filter noise
                    contours = [c for c in contours if cv2.contourArea(c) > min_area]
                    
                    if contours:
                        # Assume largest contour is the lesion
                        lesion_contour = max(contours, key=cv2.contourArea)
                        
                        # Calculate metrics
                        # We can use the calculator's advanced metrics or simple bounding box
                        
                        # Create a clean mask for the lesion to use advanced calculator methods
                        lesion_mask = np.zeros_like(binary)
                        cv2.drawContours(lesion_mask, [lesion_contour], -1, 255, -1)
                        
                        # Calculate!
                        # Pass image for color variation analysis
                        metrics = calculator.calculate_advanced_metrics(lesion_mask, image=lesion_bgr)
                        
                        lesion_measurements = {
                            "width_mm": round(float(metrics.get("min_diameter_mm", 0)), 1),
                            "height_mm": round(float(metrics.get("max_diameter_mm", 0)), 1),
                            "area_mm2": round(float(metrics.get("area_mm2", 0)), 1),
                            "found": True,
                            "has_scale": True,  # Coin reference available
                            "abcd": {
                                "asymmetry": round(float(metrics.get("asymmetry_index", 0)), 3),
                                "border": round(float(metrics.get("border_irregularity", 0)), 3),
                                "color": round(float(metrics.get("color_variation", 0)), 3),
                                "diameter": round(float(metrics.get("max_diameter_mm", 0)), 1)
                            }
                        }
                        
                        # Generate Mask Image for Frontend
                        # Create visual mask (green overlay on black background or just the white mask)
                        # Let's send the binary mask as a transparent PNG or just the white shape on black
                        _, buffer = cv2.imencode('.png', lesion_mask)
                        import base64
                        mask_base64 = "data:image/png;base64," + base64.b64encode(buffer).decode('utf-8')
                        lesion_measurements["mask_image"] = mask_base64
                        
                        # ---- Create annotated image ----
                        annotated_img = lesion_bgr.copy()
                        cv2.drawContours(annotated_img, [lesion_contour], -1, (0, 255, 0), 2)
                        x, y, w, h = cv2.boundingRect(lesion_contour)
                        cv2.rectangle(annotated_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
                        
                        # Text
                        width_mm = lesion_measurements["width_mm"]
                        height_mm = lesion_measurements["height_mm"]
                        text = f"{width_mm}mm x {height_mm}mm"
                        
                        # Put text above the box
                        cv2.putText(annotated_img, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                                    0.9, (255, 0, 0), 2)
                                    
                        _, buffer_ann = cv2.imencode('.jpg', annotated_img)
                        annotated_base64 = "data:image/jpeg;base64," + base64.b64encode(buffer_ann).decode('utf-8')
                        lesion_measurements["annotated_image"] = annotated_base64
                        
                        # ---- Generate ABCD Visualizations ----
                        try:
                            print("DEBUG: Generating ABCD visualizations...")
                            abcd_viz = generate_all_visualizations(
                                lesion_mask,
                                lesion_bgr,
                                metrics
                            )
                            
                            # Add visualizations to response
                            lesion_measurements["abcd_visualizations"] = {
                                "asymmetry_image": abcd_viz.get("asymmetry_image"),
                                "diameter_image": abcd_viz.get("diameter_image"),
                                "composite_image": abcd_viz.get("composite_image")
                            }
                            
                            # Add percentage scores
                            lesion_measurements["abcd_percentages"] = abcd_viz.get("percentages", {})
                            
                            print(f"DEBUG: ABCD visualizations generated successfully")
                            print(f"DEBUG: ABCD Percentages: {abcd_viz.get('percentages')}")
                        except Exception as viz_err:
                            print(f"ERROR: ABCD visualization generation failed: {viz_err}")
                            traceback.print_exc()
                            # Continue without visualizations if they fail

                        
                        print(f"DEBUG: Lesion measured: {lesion_measurements}")
                    else:
                        print("DEBUG: No significant contours found after filtering.")
                else:
                    print("DEBUG: No contours found.")

            except Exception as e:
                print(f"ERROR: Lesion measurement failed: {e}")
                traceback.print_exc()
        else:
            # No coin detected - perform ABCD analysis without real-world measurements
            print(f"DEBUG: NO COIN DETECTED - Starting fallback ABCD analysis. Coin result: {coin_result}")
            try:
                print("DEBUG: No coin detected - performing pixel-based ABCD analysis...")
                from coin_detection.measurement.lesion_calculator import LesionCalculator
                
                calculator = LesionCalculator()
                # No scale factor - will use pixel measurements
                
                # Reuse the lesion image that was already read at the top
                # lesion_bgr was already created in coin detection section
                if 'lesion_bgr' not in locals():
                    # If lesion_bgr wasn't created (no coin detection attempt), create it now
                    lesion_bgr = cv2.cvtColor(lesion, cv2.COLOR_RGB2BGR)
                
                # Apply GrabCut segmentation
                scale_percent = 50
                width = int(lesion_bgr.shape[1] * scale_percent / 100)
                height = int(lesion_bgr.shape[0] * scale_percent / 100)
                small_img = cv2.resize(lesion_bgr, (width, height), interpolation=cv2.INTER_AREA)
                
                mask = np.zeros(small_img.shape[:2], np.uint8)
                
                # Use smaller ROI - center 40% of image (30% margin on each side)
                # This assumes lesion is in the center and relatively small
                margin_x = int(width * 0.30)
                margin_y = int(height * 0.30)
                rect = (margin_x, margin_y, width - 2*margin_x, height - 2*margin_y)
                
                print(f"DEBUG: Image size: {width}x{height}, ROI rect: {rect}")
                
                bgdModel = np.zeros((1, 65), np.float64)
                fgdModel = np.zeros((1, 65), np.float64)
                
                cv2.grabCut(small_img, mask, rect, bgdModel, fgdModel, 10, cv2.GC_INIT_WITH_RECT)
                
                mask2 = np.where((mask == 1) | (mask == 3), 1, 0).astype('uint8')
                
                # Apply morphological operations
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                mask2 = cv2.morphologyEx(mask2, cv2.MORPH_CLOSE, kernel, iterations=2)
                mask2 = cv2.morphologyEx(mask2, cv2.MORPH_OPEN, kernel, iterations=1)
                
                # Fill holes
                contours_temp, _ = cv2.findContours(mask2.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if contours_temp:
                    largest_contour = max(contours_temp, key=cv2.contourArea)
                    mask2 = np.zeros_like(mask2)
                    cv2.drawContours(mask2, [largest_contour], -1, 1, -1)
                
                # Check if need to invert
                roi_center_x, roi_center_y = rect[0] + rect[2]//2, rect[1] + rect[3]//2
                center_val = mask2[roi_center_y, roi_center_x]
                if center_val == 0:
                    print("DEBUG: Inverting mask - lesion detected as background")
                    mask2 = 1 - mask2
                
                # Upscale mask
                final_mask = cv2.resize(mask2, (lesion_bgr.shape[1], lesion_bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
                binary = final_mask * 255
                
                # Find contours
                contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                if contours:
                    contours = [c for c in contours if cv2.contourArea(c) > 100]
                    
                    if contours:
                        lesion_contour = max(contours, key=cv2.contourArea)
                        
                        # Validate that the mask isn't selecting the entire image
                        # Calculate what percentage of the image the lesion takes up
                        contour_area = cv2.contourArea(lesion_contour)
                        total_image_area = lesion_bgr.shape[0] * lesion_bgr.shape[1]
                        area_percentage = (contour_area / total_image_area) * 100
                        
                        print(f"DEBUG: Lesion contour area: {contour_area} pixels")
                        print(f"DEBUG: Total image area: {total_image_area} pixels")
                        print(f"DEBUG: Lesion covers {area_percentage:.1f}% of image")
                        
                        # If lesion covers more than 60% of image, segmentation likely failed
                        if area_percentage > 60:
                            print(f"WARNING: Lesion segmentation selected {area_percentage:.1f}% of image - rejecting as unrealistic")
                        else:
                            lesion_mask = np.zeros_like(binary)
                            cv2.drawContours(lesion_mask, [lesion_contour], -1, 255, -1)
                        
                            # Calculate ABCD metrics (in pixels, not mm)
                            metrics = calculator.calculate_advanced_metrics(lesion_mask, image=lesion_bgr)
                            
                            # Don't show size measurements without coin reference
                            # Only provide ABCD analysis and mask
                            lesion_measurements = {
                                "found": True,
                                "has_scale": False,  # No coin reference
                                "abcd": {
                                    "asymmetry": round(float(metrics.get("asymmetry_index", 0)), 3),
                                    "border": round(float(metrics.get("border_irregularity", 0)), 3),
                                    "color": round(float(metrics.get("color_variation", 0)), 3),
                                    "diameter": 0  # Not available without scale
                                }
                            }
                            
                            # Generate mask image
                            _, buffer = cv2.imencode('.png', lesion_mask)
                            import base64
                            mask_base64 = "data:image/png;base64," + base64.b64encode(buffer).decode('utf-8')
                            lesion_measurements["mask_image"] = mask_base64
                            
                            # Generate annotated image
                            annotated_img = lesion_bgr.copy()
                            cv2.drawContours(annotated_img, [lesion_contour], -1, (0, 255, 0), 2)
                            x, y, w, h = cv2.boundingRect(lesion_contour)
                            cv2.rectangle(annotated_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
                            
                            # Don't show measurements on image without coin reference
                            # Just show the contour and bounding box
                            
                            _, buffer_ann = cv2.imencode('.jpg', annotated_img)
                            annotated_base64 = "data:image/jpeg;base64," + base64.b64encode(buffer_ann).decode('utf-8')
                            lesion_measurements["annotated_image"] = annotated_base64
                            
                            # Generate ABCD Visualizations
                            try:
                                print("DEBUG: Generating ABCD visualizations (no coin)...")
                                abcd_viz = generate_all_visualizations(
                                    lesion_mask,
                                    lesion_bgr,
                                    metrics
                                )
                                
                                lesion_measurements["abcd_visualizations"] = {
                                    "asymmetry_image": abcd_viz.get("asymmetry_image"),
                                    "diameter_image": abcd_viz.get("diameter_image"),
                                    "composite_image": abcd_viz.get("composite_image")
                                }
                                
                                lesion_measurements["abcd_percentages"] = abcd_viz.get("percentages", {})
                                
                                print(f"DEBUG: ABCD visualizations generated successfully (no coin)")
                                print(f"DEBUG: ABCD Percentages: {abcd_viz.get('percentages')}")
                            except Exception as viz_err:
                                print(f"ERROR: ABCD visualization generation failed: {viz_err}")
                                traceback.print_exc()
                            
                            print(f"DEBUG: Pixel-based lesion analysis complete: {lesion_measurements}")
                        
            except Exception as e:
                print(f"ERROR: Pixel-based lesion analysis failed: {e}")
                traceback.print_exc()
        

        # ---- Grad-CAM Heatmap ----
        heatmap_base64 = None
        print(f"DEBUG: Starting Grad-CAM generation...", flush=True)
        try:
            # Logic: If risky, visualize the most contributing Malignant class (0, 1, or 4)
            # Otherwise, visualize the top predicted class.
            
            gradcam_idx = None
            if malignant_risk > 0.2: 
                # Find max among malignant classes [0, 1, 4]
                # preds is [akiec, bcc, bkl, df, mel, nv, vasc]
                mal_indices = [0, 1, 4]
                mal_probs = [preds[i] for i in mal_indices]
                # Get the index (0, 1, or 2) of the max value in mal_probs
                max_mal_sub_idx = np.argmax(mal_probs)
                # Map back to original index
                gradcam_idx = mal_indices[max_mal_sub_idx]
                print(f"DEBUG: Risk > 0.2, visualizing malignant class index: {gradcam_idx}")
            else:
                # Visualize top class
                gradcam_idx = int(np.argmax(preds))
                print(f"DEBUG: Risk low, visualizing top class index: {gradcam_idx}")

            heatmap_base64 = generate_heatmap(ham_model, lesion_input, pred_index=gradcam_idx)
            if heatmap_base64:
                print(f"DEBUG: Grad-CAM generated successfully (Length: {len(heatmap_base64)})", flush=True)
            else:
                print(f"DEBUG: Grad-CAM returned None", flush=True)
        except Exception as e:
            print(f"ERROR: Grad-CAM generation failed: {e}", flush=True)
            traceback.print_exc()

        return {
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
    except Exception as e:
        print(f"CRITICAL ERROR in predict: {e}")
        traceback.print_exc()
        return {"error": f"Internal processing error: {str(e)}"}
