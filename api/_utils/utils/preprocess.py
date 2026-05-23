import cv2
import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

def preprocess_image(image, size=(224, 224)):
    image = cv2.resize(image, size)
    image = np.expand_dims(image, axis=0)
    image = preprocess_input(image)
    return image
