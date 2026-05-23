import requests
import os

# Path to the user's uploaded image from metadata
image_path = r"C:/Users/chinm/.gemini/antigravity/brain/e517520d-646c-4252-bac6-3ed01c89d172/uploaded_media_1770135183091.png"
url = "http://127.0.0.1:8000/predict"

if not os.path.exists(image_path):
    print(f"Error: Image not found at {image_path}")
    exit(1)

files = {
    'lesion_image': ('test.jpg', open(image_path, 'rb'), 'image/jpeg'),
    'skin_image': ('test.jpg', open(image_path, 'rb'), 'image/jpeg')
}

data = {
    'age': 30,
    'gender': 1,
    'bmi': 22.0,
    'smoking': 0,
    'genetic_risk': 0,
    'physical_activity': 5.0,
    'alcohol_intake': 0.0,
    'cancer_history': 0
}

try:
    print("Sending request to backend...")
    response = requests.post(url, files=files, data=data)
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(response.json())
except Exception as e:
    print(f"Failed: {e}")
