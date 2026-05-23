"""
Test script to verify the improved GradCAM implementation with lesion focus.
"""
import sys
import os
import numpy as np
import cv2
from PIL import Image

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from services.gradcam import generate_heatmap
import tensorflow as tf

def test_gradcam_with_images():
    """Test the GradCAM implementation with sample images."""
    
    # Load the model
    model_path = os.path.join(backend_path, 'models', 'ham10000_model.keras')
    print(f"Loading model from: {model_path}")
    model = tf.keras.models.load_model(model_path)
    print("Model loaded successfully!")
    
    # Test images
    test_images = ['f1.jpg', 'f2.jpg', 'f3.jpg', 'f4.jpg']
    
    for img_name in test_images:
        img_path = img_name
        if not os.path.exists(img_path):
            print(f"Image {img_name} not found, skipping...")
            continue
            
        print(f"\nProcessing {img_name}...")
        
        # Load and preprocess image
        img = Image.open(img_path).convert('RGB')
        img_array = np.array(img)
        
        # Resize to model input size
        img_array = cv2.resize(img_array, (224, 224))
        
        # Normalize (assuming the model was trained with normalization)
        img_array = img_array.astype(np.float32) / 255.0
        
        # Generate heatmap
        heatmap_result = generate_heatmap(model, img_array, alpha=0.6)
        
        if heatmap_result:
            # Save the result
            import base64
            from io import BytesIO
            
            # Extract base64 data
            base64_data = heatmap_result.split(',')[1]
            img_data = base64.b64decode(base64_data)
            
            # Save to file
            output_path = f"gradcam_output_{img_name}"
            with open(output_path, 'wb') as f:
                f.write(img_data)
            
            print(f"✓ GradCAM generated successfully! Saved to: {output_path}")
        else:
            print(f"✗ Failed to generate GradCAM for {img_name}")

if __name__ == "__main__":
    test_gradcam_with_images()
