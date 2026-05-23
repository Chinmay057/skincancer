"""
Model Loader for Vercel Serverless Functions
Downloads and caches ML models from external URLs
"""
import os
import urllib.request
import tensorflow as tf
import joblib
from pathlib import Path

# Environment variables for model URLs (set in Vercel dashboard)
# Fallback to placeholder URLs if not set
MODEL_URLS = {
    "ham10000": os.getenv(
        "HAM10000_MODEL_URL",
        "https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/ham10000_model.keras"
    ),
    "fitzpatrick": os.getenv(
        "FITZPATRICK_MODEL_URL", 
        "https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/fitzpatrick_model.keras"
    ),
    "tabular": os.getenv(
        "TABULAR_MODEL_URL",
        "https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/tabular_model.pkl"
    )
}

# Vercel serverless functions have /tmp available for caching
CACHE_DIR = "/tmp/models"

# Global model cache to reuse across warm starts
_model_cache = {}


def ensure_cache_dir():
    """Create cache directory if it doesn't exist"""
    os.makedirs(CACHE_DIR, exist_ok=True)


def download_model(model_name: str) -> str:
    """
    Download model from external URL to /tmp cache
    
    Args:
        model_name: One of 'ham10000', 'fitzpatrick', 'tabular'
        
    Returns:
        Path to cached model file
    """
    if model_name not in MODEL_URLS:
        raise ValueError(f"Unknown model: {model_name}")
    
    ensure_cache_dir()
    
    # Determine file extension
    url = MODEL_URLS[model_name]
    ext = ".keras" if "keras" in url else ".pkl"
    cache_path = os.path.join(CACHE_DIR, f"{model_name}_model{ext}")
    
    # Download if not cached
    if not os.path.exists(cache_path):
        print(f"Downloading {model_name} model from {url}...")
        try:
            urllib.request.urlretrieve(url, cache_path)
            print(f"Downloaded {model_name} model to {cache_path}")
        except Exception as e:
            print(f"ERROR downloading {model_name} model: {e}")
            raise
    else:
        print(f"Using cached {model_name} model from {cache_path}")
    
    return cache_path


def load_ham10000_model():
    """Load HAM10000 skin lesion classification model"""
    if "ham10000" in _model_cache:
        print("Using cached HAM10000 model from memory")
        return _model_cache["ham10000"]
    
    model_path = download_model("ham10000")
    model = tf.keras.models.load_model(model_path)
    _model_cache["ham10000"] = model
    print("HAM10000 model loaded successfully")
    return model


def load_fitzpatrick_model():
    """Load Fitzpatrick skin type classification model"""
    if "fitzpatrick" in _model_cache:
        print("Using cached Fitzpatrick model from memory")
        return _model_cache["fitzpatrick"]
    
    model_path = download_model("fitzpatrick")
    model = tf.keras.models.load_model(model_path)
    _model_cache["fitzpatrick"] = model
    print("Fitzpatrick model loaded successfully")
    return model


def load_tabular_model():
    """Load tabular clinical data model"""
    if "tabular" in _model_cache:
        print("Using cached tabular model from memory")
        return _model_cache["tabular"]
    
    model_path = download_model("tabular")
    model = joblib.load(model_path)
    _model_cache["tabular"] = model
    print("Tabular model loaded successfully")
    return model


def load_all_models():
    """
    Load all three models
    
    Returns:
        Tuple of (ham_model, fitz_model, tabular_model)
    """
    return (
        load_ham10000_model(),
        load_fitzpatrick_model(),
        load_tabular_model()
    )
