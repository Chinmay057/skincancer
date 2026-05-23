
import tensorflow as tf
import numpy as np
import sys
import os
import cv2
import matplotlib.cm as cm
from PIL import Image

# Add parent path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gradcam import make_gradcam_heatmap
from utils.preprocess import preprocess_image
from services.image_utils import read_image


# Load model
print("Loading model...")
model_path = os.path.join(os.path.dirname(__file__), "models", "ham10000_model.keras")
print(f"Loading model from {model_path}")
model = tf.keras.models.load_model(model_path)

# Load image
img_path = r"C:/Users/chinm/.gemini/antigravity/brain/b2d1b866-52db-4b41-86be-c6969c798624/uploaded_media_1770661993251.jpg"
print(f"Loading image from {img_path}")
with open(img_path, "rb") as f:
    img_bytes = f.read()

original_img = read_image(img_bytes)
preprocessed_img = preprocess_image(original_img)

print("Predicting...")
preds = model.predict(preprocessed_img)[0]
print(f"Predictions: {preds}")

# Calculate risk
# Ref from main.py: Malignant: akiec(0) + bcc(1) + mel(4)
malignant_risk = preds[0] + preds[1] + preds[4]
print(f"Malignant Risk: {malignant_risk}")

classes = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
top_class_idx = np.argmax(preds)
print(f"Top Class: {classes[top_class_idx]} ({preds[top_class_idx]})")

# Generate Heatmap for Top Class
print("Generating Heatmap for Top Class...")
heatmap = make_gradcam_heatmap(preprocessed_img, model, pred_index=top_class_idx)

# Save raw heatmap stats
print(f"Heatmap stats: min={np.min(heatmap)}, max={np.max(heatmap)}, mean={np.mean(heatmap)}")


# Create visualization (local version of generate_heatmap logic)

# Threshold: Zero out low contribution areas to reduce noise
heatmap[heatmap < 0.2] = 0

heatmap_uint8 = np.uint8(255 * heatmap)
jet = cm.get_cmap("jet")
jet_colors = jet(np.arange(256))[:, :3]
jet_heatmap = jet_colors[heatmap_uint8]

jet_heatmap = tf.keras.preprocessing.image.array_to_img(jet_heatmap)
jet_heatmap = jet_heatmap.resize((original_img.shape[1], original_img.shape[0]))
jet_heatmap = tf.keras.preprocessing.image.img_to_array(jet_heatmap)

original_img_uint8 = original_img.astype("uint8")
jet_heatmap = np.uint8(jet_heatmap)

alpha = 0.5
superimposed_img = jet_heatmap * alpha + original_img_uint8 * (1 - alpha)
superimposed_img = np.clip(superimposed_img, 0, 255).astype("uint8")

out_path = r"C:/Users/chinm/.gemini/antigravity/brain/b2d1b866-52db-4b41-86be-c6969c798624/repro_gradcam.jpg"
Image.fromarray(superimposed_img).save(out_path)
print(f"Saved visualization to {out_path}")
