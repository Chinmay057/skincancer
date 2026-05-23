"""
Quick test to verify GradCAM improvements.
"""
import sys
import os
import numpy as np
import cv2
from PIL import Image
import traceback

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from services.gradcam import generate_heatmap, segment_lesion
    import tensorflow as tf
    
    # Load the model
    model_path = os.path.join('backend', 'models', 'ham10000_model.keras')
    print(f"Loading model from: {model_path}")
    model = tf.keras.models.load_model(model_path)
    print("✓ Model loaded successfully!")
    
    # Test with one image
    img_path = 'f1.jpg'
    if os.path.exists(img_path):
        print(f"\n✓ Testing with {img_path}...")
        
        # Load and preprocess image
        img = Image.open(img_path).convert('RGB')
        img_array = np.array(img)
        
        # Resize to model input size
        img_array = cv2.resize(img_array, (224, 224))
        
        # Test lesion segmentation first
        print("Testing lesion segmentation...")
        mask = segment_lesion(img_array.copy())
        print(f"✓ Lesion mask shape: {mask.shape}, min: {mask.min():.3f}, max: {mask.max():.3f}")
        
        # Normalize for model
        img_normalized = img_array.astype(np.float32) / 255.0
        
        # Generate heatmap
        print("Generating GradCAM heatmap...")
        heatmap_result = generate_heatmap(model, img_normalized, alpha=0.6)
        
        if heatmap_result:
            # Extract base64 data
            import base64
            base64_data = heatmap_result.split(',')[1]
            img_data = base64.b64decode(base64_data)
            
            # Save to file
            output_path = "gradcam_test_output.jpg"
            with open(output_path, 'wb') as f:
                f.write(img_data)
            
            print(f"✓ GradCAM generated successfully!")
            print(f"✓ Saved to: {output_path}")
        else:
            print("✗ Failed to generate GradCAM")
    else:
        print(f"✗ Image {img_path} not found")
        
except Exception as e:
    print(f"\n✗ Error: {e}")
    traceback.print_exc()
