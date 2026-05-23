# SkinScan - AI Skin Cancer Risk Assessment System

![SkinScan Logo](frontend/logo.png)

**An advanced web-based tool for early detection and risk assessment of skin cancer using deep learning, computer vision, and clinical data analysis.**

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Models & Algorithms](#models--algorithms)
- [Contributing](#contributing)

---

## 🎯 Overview

SkinScan is a comprehensive skin cancer risk assessment platform that combines:
- **Deep Learning** for lesion classification (HAM10000 dataset)
- **Computer Vision** for precise lesion measurements using coin reference
- **Clinical Data Analysis** for personalized risk scoring
- **ABCD Rule Visualization** for melanoma detection criteria
- **Grad-CAM Heatmaps** for AI decision explainability

The system provides a **multi-modal risk assessment** by fusing image analysis results with patient demographics, lifestyle factors, and skin type (Fitzpatrick scale).

---

## ✨ Key Features

### 1. **Intelligent Lesion Analysis**
- **Automatic Segmentation**: GrabCut algorithm for precise lesion boundary detection
- **7-Class Classification**: 
  - Melanoma (MEL)
  - Melanocytic Nevus (NV)
  - Basal Cell Carcinoma (BCC)
  - Actinic Keratosis (AKIEC)
  - Benign Keratosis (BKL)
  - Dermatofibroma (DF)
  - Vascular Lesions (VASC)
- **Confidence Scores**: Probability distribution across all cancer types

### 2. **ABCD Geometric Interpretation**
Implements clinical dermatology criteria for melanoma detection:

- **A - Asymmetry**: Measures left-right and top-bottom symmetry
  - Visualization: Symmetry axes with difference heatmap
  - Scoring: 0-100% based on asymmetry index

- **B - Border Irregularity**: Compactness ratio analysis
  - Visualization: Color-coded contour (green → orange → red)
  - Scoring: Based on perimeter²/area normalized

- **C - Color Variation**: Statistical color diversity
  - Analysis: Standard deviation across lesion pixels
  - Scoring: 0-60 range normalized to percentages

- **D - Diameter**: Real-world size estimation
  - Visualization: Max/min diameter measurement lines
  - Scoring: 6mm threshold (clinical significance)
  - Method: Coin-based scale calibration

**Interactive Visualizations**:
- Asymmetry overlay with symmetry axes
- Diameter measurement lines with annotations
- Composite view combining all ABCD features
- Progress bars with color gradients

### 3. **Coin-Based Size Calibration**
- **Supports 12 Indian coin types** across different series:
  - Symbol Series: ₹1, ₹2, ₹5, ₹10
  - Unity Series: ₹1, ₹2, ₹10
  - Mudra Series: ₹1, ₹2
  - Connect/Metal Series: ₹5, ₹10
- **Hough Circle Detection** for automatic coin localization
- **Pixels-to-Millimeters conversion** for accurate measurements
- **ROI Selection**: User-defined region of interest for lesion

### 4. **Fitzpatrick Skin Type Analysis**
- **6-Class Classification** (Type I-VI)
- **Risk Weighting**: Higher risk for lighter skin types
- **Separate CNN Model** trained on Fitzpatrick dataset
- **Modifier Integration**: Adjusts final risk score based on skin sensitivity

### 5. **Clinical Data Integration**
- **Patient Demographics**: Age, gender, weight, height, BMI
- **Lifestyle Factors**: Physical activity, smoking, alcohol
- **Medical History**: Cancer history, genetic risk
- **Tabular Model**: Random Forest for clinical risk prediction
- **Risk Fusion**: Combines image + clinical + skin type scores

### 6. **Grad-CAM Heatmaps**
- **Visual Explainability**: Shows what the AI focuses on
- **Color-Coded Attention**: Red (high focus) → Blue (low focus)
- **Layer Analysis**: Last convolutional layer activation maps
- **Transparency**: Helps users understand AI decisions

### 7. **Advanced Image Preprocessing**
- **Hair Removal**: Morphological operations to remove hair artifacts
- **Normalization**: Consistent image scaling and color correction
- **Augmentation** (training): Rotation, flip, zoom for robustness
- **Quality Enhancement**: Contrast adjustment, noise reduction

### 8. **Bilingual Interface**
- **English & Hindi** language support
- **Real-time Switching**: Toggle without page reload
- **Comprehensive Translation**: All UI elements, instructions, labels

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND (HTML/CSS/JS)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Page 1:    │  │   Page 2:    │  │   Page 3:    │      │
│  │   Patient    │→ │   Image      │→ │   Results    │      │
│  │   Info       │  │   Upload/    │  │   Dashboard  │      │
│  │              │  │   Camera     │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP POST /predict
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  main.py (API Endpoint)              │   │
│  └───┬──────────────────┬──────────────────┬───────────┘   │
│      │                  │                  │                │
│      ↓                  ↓                  ↓                │
│  ┌────────┐      ┌────────────┐     ┌──────────────┐      │
│  │ Image  │      │  Clinical  │     │  Skin Type   │      │
│  │  CNN   │      │   Tabular  │     │     CNN      │      │
│  │(HAM10K)│      │    Model   │     │ (Fitzpatrick)│      │
│  └───┬────┘      └─────┬──────┘     └──────┬───────┘      │
│      │                 │                    │               │
│      └─────────────────┴────────────────────┘               │
│                        │                                    │
│                        ↓                                    │
│              ┌──────────────────┐                          │
│              │  Risk Fusion     │                          │
│              │  (Weighted Avg)  │                          │
│              └─────────┬────────┘                          │
│                        │                                    │
│      ┌─────────────────┼─────────────────┐                │
│      ↓                 ↓                 ↓                 │
│  ┌────────┐    ┌──────────────┐   ┌─────────────┐        │
│  │ Grad-  │    │     ABCD      │   │   Lesion    │        │
│  │  CAM   │    │ Visualizer    │   │ Measurements│        │
│  └────────┘    └──────────────┘   └─────────────┘        │
│                                                            │
└────────────────────────┬───────────────────────────────────┘
                         │ JSON Response
                         ↓
                   ┌──────────────┐
                   │   Results    │
                   │   Display    │
                   └──────────────┘
```

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.8+)
- **Deep Learning**: TensorFlow 2.x, Keras
- **Computer Vision**: OpenCV 4.x
- **ML Models**: scikit-learn, joblib
- **Image Processing**: NumPy, PIL
- **API**: RESTful with CORS support

### Frontend
- **Structure**: HTML5
- **Styling**: Vanilla CSS3
- **Logic**: Vanilla JavaScript (ES6+)
- **UI/UX**: Responsive design, mobile-first
- **Fonts**: Google Fonts (Inter)
- **Icons**: Font Awesome 6

### Models
- **HAM10000 CNN**: Skin lesion classifier
- **Fitzpatrick CNN**: Skin type classifier
- **Tabular Model**: Random Forest for clinical data
- **Preprocessing**: Custom hair removal & normalization

### Computer Vision
- **Segmentation**: GrabCut algorithm
- **Coin Detection**: Hough Circle Transform
- **Measurements**: Feret diameter, compactness, moments
- **ABCD Visualization**: Custom geometric overlay system

---

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/skincancer.git
cd skincancer
```

### Step 2: Set Up Python Environment
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Required packages:**
```
fastapi
uvicorn
tensorflow>=2.8.0
opencv-python
numpy
pillow
scikit-learn
joblib
python-multipart
```

### Step 4: Verify Models
Ensure the following model files exist in `backend/models/`:
- `ham10000_model.keras` (Lesion classifier)
- `fitzpatrick_model.keras` (Skin type classifier)
- `tabular_model.pkl` (Clinical data model)

### Step 5: Run the Application
```bash
# Option 1: Using batch file (Windows)
run_website.bat

# Option 2: Manual start
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Step 6: Access the Application
Open your browser and navigate to:
```
http://localhost:8000/index.html
```

---

## 📖 Usage

### Workflow

#### **Page 1: Patient Information**
1. Enter **age** (years)
2. Select **gender** (Male/Female)
3. Enter **weight** (kg) and **height** (cm)
4. Specify **physical activity** (hours/week)
5. Answer medical history questions:
   - Family history of skin cancer
   - Alcohol consumption
   - Smoking status
   - Previous cancer history
6. Click **SUBMIT**

#### **Page 2: Image Analysis**

**Option A: Upload Images**
1. Click on upload areas or drag and drop
2. Upload **lesion image** (with coin reference)
3. Upload **skin type image** (forearm/wrist recommended)
4. Click **ANALYZE**

**Option B: Take Photos**
1. Switch to "Take Image" tab
2. Select coin type from dropdown (12 options)
3. Click camera area to activate webcam
4. Position coin within circle overlay
5. Capture lesion image
6. Capture skin type image
7. Click **ANALYZE**

**ROI Selection:**
- Drag corners of selection box to cover lesion
- Ensure lesion is fully inside the box
- Click **Confirm Analysis**

#### **Page 3: Assessment Results**

**Risk Gauge:**
- Circular gauge with percentage (0-100%)
- Color-coded: Green (Low) → Yellow (Moderate) → Red (High)

**Detailed Scores:**
- Image Analysis Risk
- Clinical Data Risk
- Skin Type Risk Modifier

**Lesion Measurements:**
- Width, Height, Approximate Area
- Annotated image with dimensions
- View Lesion Mask button

**ABCD Geometric Analysis:**
- **Asymmetry**: Progress bar + percentage
  - Click "View Asymmetry" for symmetry axes visualization
- **Border**: Progress bar + percentage
  - Visual: Color-coded contour
- **Color**: Progress bar + percentage
  - Raw value: Standard deviation
- **Diameter**: Progress bar + percentage (6mm = 50%)
  - Click "View Diameter" for measurement lines
- **Composite**: Click "View All ABCD" for combined visualization

**Cancer Type Probabilities:**
- Highest likelihood (e.g., BCC 86.7%)
- Moderate likelihood (e.g., BKL 11.1%)
- Low likelihood (e.g., MEL 2.1%)

**Grad-CAM Heatmap:**
- Color-coded attention map
- Legend: Red (very high focus) → Blue (minimal focus)

**Actions:**
- Click **New Assessment** to restart

---

## 🔌 API Documentation

### Endpoint: `POST /predict`

**Request:**
```
Content-Type: multipart/form-data

Fields:
- lesion_image: File (JPEG/PNG)
- skin_image: File (JPEG/PNG)
- age: int
- gender: int (0=Male, 1=Female)
- weight: float (kg)
- height: float (cm)
- physical_activity: float (hours/week)
- genetic_risk: int (0=No, 1=Yes)
- alcohol_intake: int (0=No, 1=Yes)
- smoking: int (0=No, 1=Yes)
- cancer_history: int (0=No, 1=Yes)
- coin_type: str (optional, e.g., "₹5")
- coin_image_path: str (optional)
- roi_x: int (optional)
- roi_y: int (optional)
- roi_width: int (optional)
- roi_height: int (optional)
```

**Response:**
```json
{
  "final_risk": 42.5,
  "image_risk": 55.3,
  "clinical_risk": 38.2,
  "skin_modifier": 0.95,
  "class_probabilities": {
    "akiec": 2.1,
    "bcc": 86.7,
    "bkl": 11.1,
    "df": 0.01,
    "mel": 0.05,
    "nv": 0.02,
    "vasc": 0.01
  },
  "fitzpatrick_type": 4,
  "heatmap": "data:image/jpeg;base64,...",
  "lesion_analysis": {
    "mask_image": "data:image/jpeg;base64,...",
    "annotated_image": "data:image/jpeg;base64,...",
    "width_mm": 8.5,
    "height_mm": 6.2,
    "area_mm2": 52.7,
    "abcd": {
      "asymmetry": 0.35,
      "border": 1.3,
      "color": 25.5,
      "diameter": 8.5
    },
    "abcd_percentages": {
      "asymmetry": 35.0,
      "border": 30.0,
      "color": 42.5,
      "diameter": 70.8
    },
    "abcd_visualizations": {
      "asymmetry_image": "data:image/jpeg;base64,...",
      "diameter_image": "data:image/jpeg;base64,...",
      "composite_image": "data:image/jpeg;base64,..."
    }
  }
}
```

---

## 📁 Project Structure

```
skincancer/
├── backend/
│   ├── main.py                      # FastAPI application & endpoints
│   ├── models/                      # Pre-trained models
│   │   ├── ham10000_model.keras
│   │   ├── fitzpatrick_model.keras
│   │   └── tabular_model.pkl
│   ├── services/                    # Business logic
│   │   ├── abcd_visualizer.py       # ABCD geometric visualizations
│   │   ├── gradcam.py               # Grad-CAM heatmap generation
│   │   ├── hair_removal.py          # Hair artifact removal
│   │   ├── image_utils.py           # Image I/O utilities
│   │   └── risk_fusion.py           # Multi-modal risk calculation
│   ├── utils/
│   │   └── preprocess.py            # Image preprocessing pipeline
│   └── test_abcd_visualization.py   # Unit tests
│
├── coin_detection/
│   ├── config.py                    # Coin database & parameters
│   ├── measurement/
│   │   ├── coin_detector.py         # Hough circle detection
│   │   ├── lesion_calculator.py     # ABCD metric calculations
│   │   └── size_estimator.py        # Pixel-to-mm conversion
│   └── segmentation/
│       └── grabcut.py               # GrabCut segmentation
│
├── frontend/
│   ├── index.html                   # Main application page
│   ├── script.js                    # Frontend logic & API calls
│   ├── style.css                    # Responsive styling
│   ├── logo.png                     # Application logo
│   └── coins/                       # Coin reference images
│       ├── 1.png, 2.png, 5.png, 10.png
│       ├── unity_1.png, unity_2.png, unity_10.png
│       ├── mudra_1.png, mudra_2.png
│       └── connect_5.png, connect_10.png, metal_5.png
│
├── opening/                         # Splash screen (optional)
├── run_website.bat                  # Windows launcher script
└── README.md                        # This file
```

---

## 🧠 Models & Algorithms

### 1. **HAM10000 CNN (Lesion Classifier)**
- **Architecture**: Custom CNN with transfer learning
- **Input**: 224×224 RGB images
- **Output**: 7-class probabilities
- **Training**: HAM10000 dataset (~10,000 dermatoscopic images)
- **Accuracy**: ~85% on validation set

### 2. **Fitzpatrick CNN (Skin Type Classifier)**
- **Architecture**: Modified MobileNet
- **Input**: 224×224 RGB images (forearm/wrist)
- **Output**: 6 skin types (I-VI)
- **Purpose**: Risk modifier based on UV sensitivity

### 3. **Tabular Random Forest (Clinical Risk)**
- **Features**: Age, gender, BMI, activity, medical history
- **Output**: Clinical risk score (0-100)
- **Ensemble**: 100 decision trees

### 4. **GrabCut Segmentation**
- **Purpose**: Automatic lesion boundary detection
- **Method**: Iterative graph-cut optimization
- **Input**: ROI selected by user
- **Output**: Binary mask of lesion

### 5. **ABCD Metric Calculation**
- **Asymmetry**: Cv² distance between halves
- **Border**: Compactness ratio = perimeter²/(4π×area)
- **Color**: Standard deviation across HSV channels
- **Diameter**: Maximum Feret diameter calibrated with coin

### 6. **Grad-CAM (Explainability)**
- **Layer**: Last convolutional layer
- **Method**: Gradient-weighted class activation mapping
- **Output**: Heatmap overlay showing AI attention

---

## 🎨 Design Features

### Responsive UI
- **Desktop**: Three-column layout, side-by-side comparisons
- **Mobile**: Single-column stacking, touch-friendly controls
- **Adaptive**: Breakpoints at 768px and 480px

### Color Scheme
- **Primary**: Teal (#008080) - Medical trust
- **Secondary**: Light teal (#E0F2F1) - Calm background
- **Accent**: Red (#FF6B6B) - Risk indicators
- **Gradient Progress Bars**: Green → Yellow → Orange

### Accessibility
- **High Contrast**: Text meets WCAG AA standards
- **Font**: Inter (Google Fonts) for readability
- **Icons**: Font Awesome for universal recognition
- **Bilingual**: Hindi + English for wider reach

---

## ⚠️ Disclaimer

**SkinScan is a risk assessment tool, not a medical diagnosis.**

- Results should **NOT** replace professional medical consultation
- Always consult a dermatologist for suspicious lesions
- The AI model may have limitations and biases
- Early detection saves lives - see a doctor if concerned

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add AmazingFeature'`)
4. **Push** to the branch (`git push origin feature/AmazingFeature`)
5. **Open** a Pull Request

### Areas for Improvement
- [ ] Additional coin types (international currencies)
- [ ] Multi-lesion analysis in single image
- [ ] Time-series tracking (lesion evolution)
- [ ] Export PDF reports
- [ ] Mobile app (React Native/Flutter)
- [ ] Cloud deployment (AWS/Azure/GCP)

---

## 📄 License

This project is for educational and research purposes. 

**Medical Use**: Requires regulatory approval in your jurisdiction.

---

## 👨‍💻 Authors

- **Chinmay** - Initial development and ML models

---

## 🙏 Acknowledgments

- **HAM10000 Dataset**: Tschandl et al., Vienna Medical University
- **Fitzpatrick Skin Type Dataset**: Open-source dermatology research
- **OpenCV Community**: Computer vision algorithms
- **TensorFlow Team**: Deep learning framework
- **FastAPI**: Modern Python API framework

---

## 📧 Contact

For questions, suggestions, or collaboration:
- **GitHub**: [Your GitHub Profile]
- **Email**: your.email@example.com

---

**⭐ Star this repo if you found it helpful!**

**🩺 Early Detection Saves Lives 🩺**
