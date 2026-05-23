import tensorflow as tf
import numpy as np
import cv2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

# Load model
try:
    model = tf.keras.models.load_model("models/ham10000_model.keras")
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    exit()

def test_image(path):
    print(f"\nTesting: {path}")
    image = cv2.imread(path)
    if image is None:
        print("Could not read image.")
        return
        
    # Convert BGR to RGB (Simulating the fix we did in main.py)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Preprocess
    image = cv2.resize(image, (224, 224))
    image = np.expand_dims(image, axis=0)
    image = preprocess_input(image)
    
    # Predict
    preds = model.predict(image)[0]
    
    classes = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
    
    for i, prob in enumerate(preds):
        print(f"{classes[i]}: {prob:.5f}")
        
    malignant = preds[0] + preds[1] + preds[4]
    print(f"Malignant Sum (0+1+4): {malignant:.5f}")

# Test with the user's uploaded image
test_image(r"C:/Users/chinm/.gemini/antigravity/brain/e517520d-646c-4252-bac6-3ed01c89d172/uploaded_media_1770135183091.png")
