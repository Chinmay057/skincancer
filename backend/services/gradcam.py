import numpy as np
import tensorflow as tf
import cv2
import matplotlib.cm as cm
from io import BytesIO
import base64
from PIL import Image
from scipy import ndimage

def segment_lesion(img_array):
    """
    Segment the lesion area from the skin image.
    Returns a binary mask where the lesion is white (1) and background is black (0).
    """
    # Convert to uint8 if needed
    if img_array.dtype == np.float32 or img_array.dtype == np.float64:
        if np.max(img_array) <= 1.05:
            img_array = (img_array * 255).astype(np.uint8)
        else:
            img_array = img_array.astype(np.uint8)
    
    # Convert to LAB color space (better for skin lesion segmentation)
    lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    
    # Apply CLAHE to L-channel for better contrast
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    l_channel = clahe.apply(l_channel)
    
    # Merge back
    lab = cv2.merge([l_channel, a_channel, b_channel])
    enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    
    # Convert to grayscale
    gray = cv2.cvtColor(enhanced, cv2.COLOR_RGB2GRAY)
    
    # Apply Otsu's thresholding
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # Morphological operations to clean up the mask
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    
    # Find the largest contour (assumed to be the lesion)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(contours) == 0:
        # If no contour found, return a central circular mask as fallback
        mask = np.zeros(img_array.shape[:2], dtype=np.uint8)
        center = (mask.shape[1] // 2, mask.shape[0] // 2)
        radius = min(mask.shape[0], mask.shape[1]) // 3
        cv2.circle(mask, center, radius, 255, -1)
        return mask / 255.0
    
    # Get the largest contour
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Create mask from the largest contour
    mask = np.zeros(img_array.shape[:2], dtype=np.uint8)
    cv2.drawContours(mask, [largest_contour], -1, 255, -1)
    
    # Apply slight dilation to ensure we capture edges
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.dilate(mask, kernel, iterations=1)
    
    # Apply Gaussian blur for smooth edges
    mask = cv2.GaussianBlur(mask, (11, 11), 0)
    
    # Normalize to 0-1 range
    mask = mask.astype(np.float32) / 255.0
    
    return mask

def get_img_array(img_array, size):
    # img_array is assumed to be (height, width, channels)
    # We need to resize it to the model's expected size if not already
    # The current preprocess_image already resizes to (224, 224) usually
    if img_array.shape[:2] != size:
        img_array = cv2.resize(img_array, size)
    
    # Expand dims to (1, 224, 224, 3)
    array = np.expand_dims(img_array, axis=0)
    return array

def make_gradcam_heatmap(img_array, model, last_conv_layer_name=None, pred_index=None):
    """
    Generate Grad-CAM heatmap for a given image and model.
    """
    
    # If no layer name is provided, try to find the last Conv2D layer
    # For EfficientNet/MobileNet style models, "top_conv" is usually the one we want.
    if last_conv_layer_name is None:
        last_conv_layer_name = "top_conv"
    
    print(f"DEBUG: Grad-CAM using layer: {last_conv_layer_name}", flush=True)

    try:
        model.get_layer(last_conv_layer_name)
    except ValueError:
        # Fallback if top_conv doesn't exist (unexpected)
        print(f"DEBUG: Layer {last_conv_layer_name} not found, falling back to auto-search", flush=True)
        last_conv_layer_name = None
        for layer in reversed(model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv_layer_name = layer.name
                break
    
    if last_conv_layer_name is None:
        print("ERROR: Could not find a Conv2D layer.", flush=True)
        raise ValueError("Could not find a Conv2D layer in the model.")

    # Create a model that maps the input image to the activations
    # of the last conv layer as well as the output predictions
    grad_model = tf.keras.models.Model(
        inputs=[model.inputs],
        outputs=[model.get_layer(last_conv_layer_name).output, model.output]
    )

    # Then, we compute the gradient of the top predicted class for our input image
    # with respect to the activations of the last conv layer
    with tf.GradientTape() as tape:
        last_conv_layer_output, preds = grad_model(img_array)
        
        print(f"DEBUG: preds type: {type(preds)}", flush=True)
        if isinstance(preds, list):
             print(f"DEBUG: preds is list of length {len(preds)}", flush=True)
             # If preds is a list, unpack it. Usually model.output might be a list.
             # Assuming single output model for ham10000
             if len(preds) == 1:
                 preds = preds[0]
        
        print(f"DEBUG: preds shape: {preds.shape}", flush=True)
        
        if pred_index is None:
            pred_index = tf.argmax(preds[0])
        class_channel = preds[:, pred_index]

    # This is the gradient of the output neuron (top predicted or chosen)
    # with regard to the output feature map of the last conv layer
    grads = tape.gradient(class_channel, last_conv_layer_output)

    # This is a vector where each entry is the mean intensity of the gradient
    # over a specific feature map channel
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    # We multiply each channel in the feature map array
    # by "how important this channel is" with regard to the top predicted class
    last_conv_layer_output = last_conv_layer_output[0]
    heatmap = last_conv_layer_output @ pooled_grads[..., tf.newaxis]
    
    # Convert to numpy and drop extra dimension
    heatmap = tf.squeeze(heatmap)
    heatmap = heatmap.numpy()

    # For visualization purpose, we will also normalize the heatmap between 0 & 1
    # Apply ReLU (only positive contributions)
    heatmap = np.maximum(heatmap, 0) / (np.max(heatmap) + 1e-10) # epsilon to avoid div by zero
    
    return heatmap

def generate_heatmap(model, img_array, alpha=0.6, pred_index=None):
    """
    Generate a heatmap overlay on the original image focused on the lesion area.
    
    Args:
        model: Loaded Keras model
        img_array: Preprocessed image array (1, 224, 224, 3) or (224, 224, 3)
        alpha: Opacity of heatmap overlay
        pred_index: Optional index of the class to visualize
    """
    try:
        # Ensure img_array is (1, 224, 224, 3)
        if len(img_array.shape) == 3:
            img_array = np.expand_dims(img_array, axis=0)
            
        # Get the original image for segmentation
        original_img = img_array[0].copy()
        if original_img.dtype == np.float32 or original_img.dtype == np.float64:
            if np.max(original_img) <= 1.05:
                original_img_uint8 = (original_img * 255).astype(np.uint8)
            else:
                original_img_uint8 = original_img.astype(np.uint8)
        else:
            original_img_uint8 = original_img
            
        # Segment the lesion to get a mask
        print("DEBUG: Segmenting lesion...", flush=True)
        lesion_mask = segment_lesion(original_img_uint8)
        print(f"DEBUG: Lesion mask shape: {lesion_mask.shape}", flush=True)
        
        # Get heatmap
        heatmap = make_gradcam_heatmap(img_array, model, pred_index=pred_index)
        print(f"DEBUG: Heatmap shape: {heatmap.shape}", flush=True)
        
        # Resize lesion mask to match heatmap dimensions
        # The heatmap typically comes from a conv layer and is smaller (e.g., 7x7)
        lesion_mask_resized = cv2.resize(lesion_mask, (heatmap.shape[1], heatmap.shape[0]), 
                                          interpolation=cv2.INTER_LINEAR)
        
        # Apply Gaussian blur to the heatmap for smoother gradients
        heatmap = cv2.GaussianBlur(heatmap, (3, 3), 0)
        
        # Apply lesion mask to focus heatmap on lesion region
        # Multiply heatmap by lesion mask to zero out areas outside the lesion
        heatmap = heatmap * lesion_mask_resized
        
        # Re-normalize after masking to use full intensity range
        if np.max(heatmap) > 0:
            heatmap = heatmap / np.max(heatmap)
        
        # Apply a lower threshold to focus on most relevant areas
        threshold = 0.15
        heatmap[heatmap < threshold] = 0
        
        # Re-normalize again after thresholding
        if np.max(heatmap) > 0:
            heatmap = heatmap / np.max(heatmap)
        
        # Apply power transformation to enhance contrast in important regions
        # This makes high-activation areas more prominent
        heatmap = np.power(heatmap, 0.7)
        
        # Rescale heatmap to a range 0-255
        heatmap_uint8 = np.uint8(255 * heatmap)

        # Use jet colormap to colorize heatmap
        jet = cm.get_cmap("jet")

        # Use RGB values of the colormap
        jet_colors = jet(np.arange(256))[:, :3]
        jet_heatmap = jet_colors[heatmap_uint8]

        # Create an image with RGB colorized heatmap
        jet_heatmap = tf.keras.preprocessing.image.array_to_img(jet_heatmap)
        jet_heatmap = jet_heatmap.resize((img_array.shape[2], img_array.shape[1]))
        jet_heatmap = tf.keras.preprocessing.image.img_to_array(jet_heatmap)

        # Resize heatmap_uint8 to final image dimensions for adaptive alpha
        heatmap_upscaled = cv2.resize(heatmap_uint8, (img_array.shape[2], img_array.shape[1]),
                                       interpolation=cv2.INTER_CUBIC)

        # Prepare original image for superimposition
        if original_img.dtype == np.float32 or original_img.dtype == np.float64:
             if np.max(original_img) <= 1.05:
                 original_img = original_img * 255
        
        original_img = np.uint8(original_img)
        jet_heatmap = np.uint8(jet_heatmap)

        # Create an adaptive alpha mask based on upscaled heatmap intensity
        # Areas with higher heatmap values will have higher alpha (more visible)
        heatmap_intensity = heatmap_upscaled.astype(np.float32) / 255.0
        heatmap_intensity = np.expand_dims(heatmap_intensity, axis=-1)
        adaptive_alpha = alpha * heatmap_intensity + 0.1 * (1 - heatmap_intensity)
        adaptive_alpha = np.clip(adaptive_alpha, 0, alpha)

        # Superimpose with adaptive alpha
        superimposed_img = jet_heatmap * adaptive_alpha + original_img * (1 - adaptive_alpha)
        superimposed_img = np.clip(superimposed_img, 0, 255).astype("uint8")

        # Save to buffer
        pil_img = Image.fromarray(superimposed_img)
        buffered = BytesIO()
        pil_img.save(buffered, format="JPEG", quality=95)
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        return "data:image/jpeg;base64," + img_str
    except Exception as e:
        print(f"Error generating Grad-CAM: {e}", flush=True)
        import traceback
        traceback.print_exc()
        return None
