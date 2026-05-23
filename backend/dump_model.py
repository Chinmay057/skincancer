import tensorflow as tf
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def dump_summary():
    try:
        model = tf.keras.models.load_model("backend/models/ham10000_model.keras")
        with open("model_summary.txt", "w") as f:
            for i, layer in enumerate(model.layers):
                f.write(f"{i}: {layer.name} ({layer.__class__.__name__})\n")
        print("Summary saved.")
    except Exception as e:
        print(f"Error: {e}")
        with open("model_summary.txt", "w") as f:
            f.write(f"Failed to load model: {e}")

if __name__ == "__main__":
    dump_summary()
