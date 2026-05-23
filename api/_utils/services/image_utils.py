import numpy as np
import cv2
from PIL import Image
from io import BytesIO

def read_image(file):
    image = Image.open(BytesIO(file)).convert("RGB")
    return np.array(image)
