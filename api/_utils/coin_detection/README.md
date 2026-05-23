# Coin-Guided Lesion Measurement System

A Python application using OpenCV to measure skin lesions with coin-based scale calibration.

## Features

- 🪙 **Coin-Based Calibration**: Uses Indian coins (₹1, ₹2, ₹5, ₹10) as reference objects
- 📏 **Accurate Measurements**: Converts pixel measurements to millimeters
- 🎯 **Real-Time Validation**: Checks for blur, lighting, and proper coin placement
- 🖱️ **Interactive UI**: Drag and resize lesion measurement box
- 🛡️ **Safety Gates**: Prevents invalid measurements with comprehensive checks
- 💾 **Data Export**: Saves measurements as JSON with captured images

## Installation

1. **Clone or download** this repository

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application**:
   ```bash
   python main.py
   ```

2. **Select a coin** from the menu (₹1, ₹2, ₹5, or ₹10)

3. **Position your camera**:
   - Hold camera approximately 10cm from the skin surface
   - Keep camera parallel to the surface
   - Ensure good lighting

4. **Place the coin**:
   - Position the selected coin fully inside the yellow circle
   - Ensure the coin is flat and in focus

5. **Mark the lesion**:
   - Click and drag the green box to position it over the lesion
   - Drag corners to resize the box
   - The box cannot overlap with the coin circle

6. **Capture measurement**:
   - Press `C` or `Space` to capture when all safety checks pass
   - Measurements are saved to the `measurements/` folder

## Keyboard Shortcuts

- `Q` - Quit application
- `C` or `Space` - Capture measurement
- `R` - Reset lesion box to default position
- `H` - Show help

## Output

Measurements are saved in the `measurements/` directory with:
- **JSON file**: Contains all measurement data
- **PNG image**: Captured frame with overlays

### Example JSON Output

```json
{
  "coin": {
    "diameter_mm": 23,
    "diameter_pixels": 115.0,
    "mm_per_pixel": 0.2
  },
  "lesion": {
    "position": {"x": 700, "y": 260},
    "dimensions_pixels": {"width": 200, "height": 150},
    "dimensions_mm": {"width": 40.0, "height": 30.0},
    "area": {"mm2": 1200.0, "cm2": 12.0}
  },
  "metadata": {
    "timestamp": "2026-01-27T19:30:00",
    "coin_type": "₹5",
    "warnings": []
  }
}
```

## System Requirements

- Python 3.7+
- Webcam or external camera
- Good lighting conditions
- One of the supported coins (₹1, ₹2, ₹5, ₹10)

## Accuracy Guidelines

For best accuracy:
- ✅ Maintain 10cm camera distance
- ✅ Keep camera parallel to surface
- ✅ Ensure good, even lighting
- ✅ Place coin completely flat
- ✅ Wait for "Ready to measure" status

## Troubleshooting

### "No coin detected"
- Ensure coin is fully inside yellow circle
- Check lighting conditions
- Make sure coin is in focus

### "Image too blurry"
- Hold camera steady
- Ensure autofocus has locked
- Move closer or farther to achieve focus

### "Lesion box overlaps with coin circle"
- Move the green box away from the yellow circle
- The coin and lesion must not overlap

### Camera not opening
- Check if another application is using the camera
- Try changing `camera_index` in `config.py`

## Project Structure

```
coin_detection/
├── main.py                 # Application entry point
├── config.py              # Configuration and constants
├── requirements.txt       # Python dependencies
├── ui/                    # UI components
│   ├── coin_selector.py
│   ├── overlay_manager.py
│   └── interaction_handler.py
├── camera/                # Camera and vision
│   ├── camera_manager.py
│   └── quality_checker.py
├── measurement/           # Measurement engine
│   ├── coin_detector.py
│   └── lesion_calculator.py
├── validation/            # Safety validation
│   └── safety_gates.py
└── utils/                 # Utility functions
    └── geometry.py
```

## License

This project is provided as-is for educational and research purposes.

## Disclaimer

⚠️ **This tool is for research and educational purposes only. It is NOT a medical device and should NOT be used for clinical diagnosis without proper validation and regulatory approval.**
