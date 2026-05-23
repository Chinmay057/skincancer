import requests
import os

url = "http://127.0.0.1:8000/predict"

# 1. Create dummy images
with open("dummy_lesion.jpg", "wb") as f:
    f.write(os.urandom(1024)) # Dummy content, might fail image open if not valid image
with open("dummy_skin.jpg", "wb") as f:
    f.write(os.urandom(1024))

# We need valid images actually
# Let's try to use minimal valid jpg bytes
# Use real image
real_img_path = r"c:\Users\chinm\.gemini\antigravity\brain\b1c16997-d674-41ad-b245-89894fc5e76e\uploaded_media_1770216623407.png"
with open(real_img_path, "rb") as f:
    img_bytes = f.read()

files = {
    "lesion_image": ("lesion.png", img_bytes, "image/png"),
    "skin_image": ("skin.png", img_bytes, "image/png")
}

data = {
    "age": 30,
    "gender": 0,
    "bmi": 22.5,
    "smoking": 0,
    "genetic_risk": 0,
    "physical_activity": 5,
    "alcohol_intake": 1,
    "cancer_history": 0,
    "coin_type": "" 
}

try:
    print("Sending request to backend...")
    resp = requests.post(url, files=files, data=data)
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}")
except Exception as e:
    print(f"Request failed: {e}")
