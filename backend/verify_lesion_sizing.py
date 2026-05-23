
import sys
import os
import cv2
import numpy as np
from PIL import Image

# Add parent dir to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from coin_detection.measurement.coin_detector import CoinDetector
    from coin_detection.measurement.lesion_calculator import LesionCalculator
    from coin_detection.config import COIN_DATABASE, COIN_CIRCLE
    print("Imports success")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)

def create_synthetic_image():
    # Create a black canvas
    img = np.zeros((720, 1280, 3), dtype=np.uint8)
    
    # Draw reference circle (visual guide only)
    cv2.circle(img, (COIN_CIRCLE["center_x"], COIN_CIRCLE["center_y"]), 
               COIN_CIRCLE["radius"], (0, 255, 255), 2)
    
    # Draw a "Coin" (White circle filled) at the reference center
    # Let's make it match the reference circle for perfect detection
    cv2.circle(img, (COIN_CIRCLE["center_x"], COIN_CIRCLE["center_y"]), 
               COIN_CIRCLE["radius"] - 5, (200, 200, 200), -1)
    
    # Draw a "Lesion" (Irregular shape)
    # Let's draw a reddish ellipse
    cv2.ellipse(img, (800, 360), (100, 60), 45, 0, 360, (50, 50, 200), -1)
    
    return img

def verify_lesion_sizing():
    print("--- Starting Lesion Sizing Verification ---")
    
    # 1. Create Image
    img = create_synthetic_image()
    cv2.imwrite("synthetic_input.jpg", img)
    print("Created synthetic_input.jpg")
    
    # 2. Setup Coin Detector
    coin_type = "₹2" # 27mm
    print(f"Using coin: {coin_type} (Diameter: {COIN_DATABASE[coin_type]['diameter_mm']}mm)")
    
    detector = CoinDetector(
        coin_diameter_mm=COIN_DATABASE[coin_type]["diameter_mm"],
        reference_circle_x=COIN_CIRCLE["center_x"],
        reference_circle_y=COIN_CIRCLE["center_y"],
        reference_circle_r=COIN_CIRCLE["radius"]
    )
    
    # 3. Detect Coin
    # CoinDetector expects BGR, our img is BGR (opencv default)
    h, w = img.shape[:2]
    detection = detector.detect_coin(img, roi=(0, 0, w, h))
    
    if not detection or not detection["detected"]:
        print(f"Coin detection failed: {detection}")
        return
        
    print(f"Coin detected! Scale: {detection['mm_per_pixel']:.4f} mm/px")
    
    # 4. Measure Lesion
    calculator = LesionCalculator()
    calculator.set_scale_factor(detection["mm_per_pixel"])
    
    # Simulate GrabCut/Segmentation (PRODUCTION LOGIC FROM main.py)
    # We know where we drew the lesion (800, 360) with axes (100, 60)
    # Ref: main.py logic
    
    # Downscale for performance (GrabCut is expensive)
    scale_percent = 50 
    width = int(img.shape[1] * scale_percent / 100)
    height = int(img.shape[0] * scale_percent / 100)
    dim = (width, height)
    
    small_img = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)
    
    # Initialize Mask
    mask_gc = np.zeros(small_img.shape[:2], np.uint8)
    
    # Define ROI (Assume we know roughly where it is for this test, or use default)
    # The synthetic lesion is at 800, 360 with size roughly 200x120
    # Let's give a generous box around it
    roi_x, roi_y, roi_w, roi_h = 600, 200, 400, 320
    
    sx = int(roi_x * scale_percent / 100)
    sy = int(roi_y * scale_percent / 100)
    sw = int(roi_w * scale_percent / 100)
    sh = int(roi_h * scale_percent / 100)
    rect = (sx, sy, sw, sh)
    
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)
    
    print("Running GrabCut...")
    cv2.grabCut(small_img, mask_gc, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)
    
    # Create mask where 0 and 2 are background, 1 and 3 are foreground
    mask2 = np.where((mask_gc == 2) | (mask_gc == 0), 0, 1).astype('uint8')
    
    # Upscale mask back to original size
    final_mask = cv2.resize(mask2, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
    
    # Convert to 0-255 format for contours
    binary = final_mask * 255
    
    # Find contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        print("No lesion contours found")
        return
        
    lesion_contour = max(contours, key=cv2.contourArea)
    
    # Create clean lesion mask (White on Black)
    lesion_mask = np.zeros_like(binary)
    cv2.drawContours(lesion_mask, [lesion_contour], -1, 255, -1)
    
    # Save the mask
    cv2.imwrite("lesion_mask_output_grabcut.png", lesion_mask)
    print("Saved lesion_mask_output_grabcut.png (White lesion on black background)")
    
    # Metrics
    metrics = calculator.calculate_advanced_metrics(lesion_mask, image=img)
    
    print("\nCalculated Metrics:")
    print(f"  Width: {metrics.get('min_diameter_mm', 0):.2f} mm") # Note: min/max diameter might not align exactly with width/height axes
    print(f"  Height: {metrics.get('max_diameter_mm', 0):.2f} mm")
    print(f"  Area: {metrics.get('area_mm2', 0):.2f} mm²")

    # Generate Annotated Image (Logic from main.py)
    annotated_img = img.copy()
    cv2.drawContours(annotated_img, [lesion_contour], -1, (0, 255, 0), 2)
    x, y, w, h = cv2.boundingRect(lesion_contour)
    cv2.rectangle(annotated_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
    text = f"{metrics.get('min_diameter_mm', 0):.1f}mm x {metrics.get('max_diameter_mm', 0):.1f}mm" # approx
    cv2.putText(annotated_img, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                0.9, (255, 0, 0), 2)
    
    cv2.imwrite("annotated_lesion_output.jpg", annotated_img)
    print("Saved annotated_lesion_output.jpg")

    
    # Expected values
    # Ellipse axes (100, 60) pixels
    # Coin radius ~95 pixels (radius filled was 100-5) -> Diameter ~190 px
    # Coin real diameter 27mm
    # Scale ~ 27 / 190 = 0.142 mm/px
    # Expeted Max Diameter (200px) * 0.142 = 28.4 mm
    # Expected Min Diameter (120px) * 0.142 = 17.0 mm
    
    print("\nVerification:")
    print("  Check if lesion_mask_output.png is white shape on black background.")
    print("  Check if metrics seem reasonable.")

if __name__ == "__main__":
    verify_lesion_sizing()
