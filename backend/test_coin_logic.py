import sys
import os
import cv2
import numpy as np
from PIL import Image

# Add parent dir
sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))

try:
    from coin_detection.measurement.coin_detector import CoinDetector
    from coin_detection.config import COIN_DATABASE, COIN_CIRCLE
    print("Imports success")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)

def test_pipeline():
    # Create a dummy image (RGB)
    img = np.zeros((720, 1280, 3), dtype=np.uint8)
    cv2.circle(img, (640, 360), 100, (255, 255, 255), -1) # Coin-ish
    
    # Mock read_image
    pil_img = Image.fromarray(img)
    lesion = np.array(pil_img)
    
    # Mock main.py logic
    coin_type = "₹2" # Check if this key exists
    if coin_type in COIN_DATABASE:
        print(f"Testing coin: {coin_type}")
        detector = CoinDetector(
            coin_diameter_mm=COIN_DATABASE[coin_type]["diameter_mm"],
            reference_circle_x=COIN_CIRCLE["center_x"],
            reference_circle_y=COIN_CIRCLE["center_y"],
            reference_circle_r=COIN_CIRCLE["radius"]
        )
        
        # Conversion
        try:
            lesion_bgr = cv2.cvtColor(lesion, cv2.COLOR_RGB2BGR)
            print("Conversion RGB->BGR success")
        except Exception as e:
            print(f"Conversion failed: {e}")
            return

        # Detection
        try:
            h, w = lesion.shape[:2]
            detection = detector.detect_coin(lesion_bgr, roi=(0, 0, w, h))
            print(f"Detection result: {detection}")
        except Exception as e:
            print(f"Detection failed: {e}")

test_pipeline()
