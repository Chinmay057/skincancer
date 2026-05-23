import tensorflow as tf
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gradcam import generate_heatmap

def test():
    print("Loading model...", flush=True)
    try:
        model = tf.keras.models.load_model("backend/models/ham10000_model.keras")
    except:
        model = tf.keras.models.load_model("models/ham10000_model.keras")
        
    print("Model loaded.", flush=True)
    
    img = np.random.rand(1, 224, 224, 3).astype(np.float32)
    
    print("Generating heatmap...", flush=True)
    heatmap = generate_heatmap(model, img)
    
    if heatmap:
        print("Success! Heatmap generated.", flush=True)
        print(heatmap[:50], flush=True)
    else:
        print("Failed! Heatmap is None.", flush=True)

if __name__ == "__main__":
    test()
