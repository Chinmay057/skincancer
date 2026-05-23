import tensorflow as tf
import numpy as np
import sys
import os

# Add parent path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gradcam import generate_heatmap

def debug():
    print("Loading model...")
    try:
        model = tf.keras.models.load_model("models/ham10000_model.keras")
        print("Model loaded.")
    except Exception as e:
        print(f"Failed to load model: {e}")
        return

    print("\n--- Model Summary ---")
    model.summary()
    
    print("\n--- Testing Grad-CAM ---")
    dummy_img = np.random.rand(224, 224, 3).astype(np.float32)
    # Preprocess usually expands dims
    
    try:
        heatmap = generate_heatmap(model, dummy_img)
        if heatmap:
            print(f"\nSUCCESS: Heatmap generated. Length: {len(heatmap)}")
        else:
            print("\nFAILURE: Heatmap returned None")
    except Exception as e:
        print(f"\nCRITICAL FAILURE: {e}")

if __name__ == "__main__":
    debug()
