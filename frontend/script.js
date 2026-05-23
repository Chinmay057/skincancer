// Use Vercel serverless API endpoint (works in both dev and production)
const API_URL = `/api/predict`;


// Language translations
const translations = {
    en: {
        tagline: "A Tool to Help Predict Early Skin Cancer",
        page1_title: "Enter Patient Information",
        age_label: "Enter your age",
        gender_label: "Select your gender",
        weight_label: "Enter your weight (kg)",
        height_label: "Enter your height (cm)",
        activity_label: "How many hours per week do you exercise?",
        family_history_label: "Is there a family history of skin cancer?",
        alcohol_label: "Do you drink alcohol?",
        smoking_label: "Do you smoke?",
        cancer_history_label: "Have you ever been diagnosed with cancer?",
        select_option: "Select",
        male: "Male",
        female: "Female",
        yes: "Yes",
        no: "No",
        submit_btn: "SUBMIT",
        page2_title: "Image Analysis",
        lesion_image_title: "Lesion Image",
        skin_image_title: "Skin Type Image (Fitzpatrick)",
        no_image: "No image selected",
        upload_image: "Upload Image",
        take_image: "Take Image",
        instructions_title: "Image Upload Instructions",
        inst_1: "1) Upload a clear, well-lit photo of the skin lesion",
        inst_2: "2) Ensure the lesion is centered and in focus",
        inst_3: "3) Include a small area of surrounding skin",
        inst_4: "4) Avoid filters, blur, or heavy shadows",
        inst_5: "5) Do not apply makeup, cream, or ointment",
        inst_6: "6) Remove hair, jewelry, or clothing covering the area",
        inst_7: "7) Use the original image (no edits or screenshots)",
        coin_ref_title: "How to Take the Photo (With Coin for Size Reference)",
        coin_1: "1) Place the selected coin flat on the skin next to the lesion",
        coin_2: "2) Ensure both the coin and lesion are fully visible",
        coin_3: "3) Fill the circle with the coin",
        coin_4: "4) Keep the lesion beside the coin (do not overlap)",
        coin_5: "5) Hold the camera directly above the skin",
        coin_6: "6) Use good lighting and sharp focus",
        coin_7: "7) Avoid filters, zoom, or edits",
        coin_8: "8) Do not apply makeup, cream, or ointment before taking the photo",
        coin_9: "9) Remove hair, jewelry, or clothing covering the area",
        analyze_btn: "ANALYZE",
        page3_title: "RESULTS",
        low_risk: "Low Risk",
        moderate_risk: "Moderate Risk",
        high_risk: "High Risk",
        critical_risk: "Critical Risk",
        detailed_scores: "Risk Breakdown",
        image_risk_label: "Skin Cancer Risk Estimated from Image Analysis:",
        clinical_risk_label: "Skin Cancer Risk Estimated from Patient Information:",
        skin_risk_label: "Skin Cancer Risk Adjustment Based on Skin Type:",
        cancer_types: "Types of Skin Cancer (Probability)",
        heatmap_title: "Areas of Concern in the Image",
        color_index: "Color Index:",
        very_high: "Red → Very High Focus / High Risk Area",
        high: "Orange → High Focus / Elevated Risk Area",
        moderate: "Yellow → Moderate Focus Area",
        low: "Green → Low Focus Area",
        very_low: "Light Blue → Very Low Focus Area",
        minimal: "Dark Blue → Minimal or No Focus",
        legend_desc: "Warmer colors indicate areas the AI focused on most, while cooler colors indicate lower importance.",
        disclaimer: "This is a risk assessment tool and does not replace a professional medical diagnosis.",
        new_assessment: "New Assessment",
        capture: "Capture",
        // New Translations
        app_subtitle: "A Tool to Help Predict Early Skin Cancer",
        select_coin_ref: "Select Coin Reference",
        select_coin_placeholder: "Select Coin ▼",
        click_to_take: "CLICK TO TAKE PICTURE",
        upload_tab: "Upload Image",
        take_tab: "Take Image"
    },
    hi: {
        tagline: "प्रारंभिक त्वचा कैंसर की भविष्यवाणी करने में मदद करने के लिए एक उपकरण",
        page1_title: "रोगी की जानकारी दर्ज करें",
        age_label: "अपनी उम्र दर्ज करें",
        gender_label: "अपना लिंग चुनें",
        weight_label: "अपना वजन दर्ज करें (किग्रा)",
        height_label: "अपनी ऊंचाई दर्ज करें (सेमी)",
        activity_label: "आप प्रति सप्ताह कितने घंटे व्यायाम करते हैं?",
        family_history_label: "क्या त्वचा कैंसर का कोई पारिवारिक इतिहास है?",
        alcohol_label: "क्या आप शराब पीते हैं?",
        smoking_label: "क्या आप धूम्रपान करते हैं?",
        cancer_history_label: "क्या आपको कभी कैंसर का निदान हुआ है?",
        select_option: "चुनें",
        male: "पुरुष",
        female: "महिला",
        yes: "हाँ",
        no: "नहीं",
        submit_btn: "जमा करें",
        page2_title: "छवि विश्लेषण",
        lesion_image_title: "घाव की छवि",
        skin_image_title: "त्वचा प्रकार छवि (फिट्जपैट्रिक)",
        no_image: "कोई छवि नहीं चुनी गई",
        upload_image: "छवि अपलोड करें",
        take_image: "छवि लें",
        instructions_title: "छवि अपलोड निर्देश",
        inst_1: "1) त्वचा के घाव की स्पष्ट, अच्छी रोशनी वाली तस्वीर अपलोड करें",
        inst_2: "2) सुनिश्चित करें कि घाव केंद्रित और फोकस में है",
        inst_3: "3) आसपास की त्वचा का एक छोटा क्षेत्र शामिल करें",
        inst_4: "4) फिल्टर, धुंधलापन या भारी छाया से बचें",
        inst_5: "5) मेकअप, क्रीम या मरहम न लगाएं",
        inst_6: "6) क्षेत्र को कवर करने वाले बाल, गहने या कपड़े हटा दें",
        inst_7: "7)मूल छवि का उपयोग करें (कोई संपादन या स्क्रीनशॉट नहीं)",
        coin_ref_title: "फोटो कैसे लें (आकार संदर्भ के लिए सिक्के के साथ)",
        coin_1: "1) चयनित सिक्के को घाव के बगल में त्वचा पर सपाट रखें",
        coin_2: "2) सुनिश्चित करें कि सिक्का और घाव दोनों पूरी तरह से दिखाई दे रहे हैं",
        coin_3: "3) सिक्के से वृत्त को भरें",
        coin_4: "4) घाव को सिक्के के बगल में रखें (ओवरलैप न करें)",
        coin_5: "5) कैमरा सीधे त्वचा के ऊपर रखें",
        coin_6: "6) अच्छी रोशनी और तेज फोकस का उपयोग करें",
        coin_7: "7) फ़िल्टर, ज़ूम या किसी भी प्रकार के संपादन से बचें।",
        coin_8: "8) फोटो से पहले मेकअप, क्रीम या मलहम न लगाएं",
        coin_9: "9) क्षेत्र को कवर करने वाले बाल, गहने या कपड़े हटा दें",
        analyze_btn: "विश्लेषण करें",
        page3_title: "परिणाम",
        low_risk: "कम जोखिम",
        moderate_risk: "मध्यम जोखिम",
        high_risk: "उच्च जोखिम",
        critical_risk: "गंभीर जोखिम",
        detailed_scores: "जोखिम विवरण",
        image_risk_label: "छवि विश्लेषण से अनुमानित त्वचा कैंसर जोखिम:",
        clinical_risk_label: "रोगी की जानकारी से अनुमानित त्वचा कैंसर जोखिम:",
        skin_risk_label: "त्वचा प्रकार के आधार पर त्वचा कैंसर जोखिम समायोजन:",
        cancer_types: "त्वचा कैंसर के प्रकार (संभावना)",
        heatmap_title: "छवि में चिंता के क्षेत्र",
        color_index: "रंग सूचकांक:",
        very_high: "लाल → बहुत उच्च फोकस / उच्च जोखिम क्षेत्र",
        high: "नारंगी → उच्च फोकस / ऊंचा जोखिम क्षेत्र",
        moderate: "पीला → मध्यम फोकस क्षेत्र",
        low: "हरा → कम फोकस क्षेत्र",
        very_low: "हल्का नीला → बहुत कम फोकस क्षेत्र",
        minimal: "गहरा नीला → न्यूनतम या कोई फोकस नहीं",
        legend_desc: "गर्म रंग उन क्षेत्रों को दर्शाते हैं जिन पर एआई ने सबसे अधिक ध्यान दिया, जबकि ठंडे रंग कम महत्व को दर्शाते हैं।",
        disclaimer: "यह एक जोखिम मूल्यांकन उपकरण है और यह पेशेवर चिकित्सा निदान का स्थान नहीं लेता है।",
        new_assessment: "नया मूल्यांकन",
        capture: "कैप्चर करें",
        // New Translations
        app_subtitle: "प्रारंभिक त्वचा कैंसर की भविष्यवाणी करने में मदद करने के लिए एक उपकरण",
        select_coin_ref: "सिक्का संदर्भ चुनें",
        select_coin_placeholder: "सिक्का चुनें ▼",
        click_to_take: "फोटो लेने के लिए क्लिक करें",
        upload_tab: "छवि अपलोड करें",
        take_tab: "छवि लें"
    }
};

let currentLang = 'en';
let currentPage = 1;
let patientData = {};
let lesionImageFile = null;
let skinImageFile = null;
let cameraStream = null;
let currentCameraTarget = null;

document.addEventListener('DOMContentLoaded', () => {
    initializeLanguageToggle();
    initializeNavigation();
    initializeImageHandling();
    initializeCamera();
});

// ============ LANGUAGE TOGGLE ============
function initializeLanguageToggle() {
    const langCheckbox = document.getElementById('language-checkbox');
    const hiLabel = document.getElementById('lang-hi-label');
    const enLabel = document.getElementById('lang-en-label');

    langCheckbox.addEventListener('change', () => {
        currentLang = langCheckbox.checked ? 'hi' : 'en';
        updateLanguage();

        // Update label styles
        if (currentLang === 'hi') {
            hiLabel.style.fontWeight = 'bold';
            hiLabel.style.color = '#008080';
            enLabel.style.fontWeight = 'normal';
            enLabel.style.color = 'grey';
        } else {
            enLabel.style.fontWeight = 'bold';
            enLabel.style.color = '#008080';
            hiLabel.style.fontWeight = 'normal';
            hiLabel.style.color = 'grey';
        }
    });
}

function updateLanguage() {
    const elements = document.querySelectorAll('[data-translate]');
    elements.forEach(el => {
        const key = el.dataset.translate;
        if (translations[currentLang][key]) {
            if (el.tagName === 'INPUT' || el.tagName === 'BUTTON') {
                if (el.type === 'submit' || el.type === 'button') {
                    el.textContent = translations[currentLang][key];
                } else {
                    el.placeholder = translations[currentLang][key];
                }
            } else if (el.tagName === 'OPTION') {
                el.textContent = translations[currentLang][key];
            } else {
                el.textContent = translations[currentLang][key];
            }
        }
    });

    // Manual Updates for elements not using data-translate or dynamic
    const subtitle = document.querySelector('.app-subtitle');
    if (subtitle && translations[currentLang].app_subtitle) {
        subtitle.textContent = translations[currentLang].app_subtitle;
    }

    const tabUpload = document.getElementById('tab-upload');
    if (tabUpload && translations[currentLang].upload_tab) {
        tabUpload.textContent = translations[currentLang].upload_tab;
    }

    const tabTake = document.getElementById('tab-take');
    if (tabTake && translations[currentLang].take_tab) {
        tabTake.textContent = translations[currentLang].take_tab;
    }

    const coinHeader = document.querySelector('.coin-selector-container h4');
    if (coinHeader && translations[currentLang].select_coin_ref) {
        coinHeader.textContent = translations[currentLang].select_coin_ref;
    }

    const coinLabel = document.getElementById('selected-coin-label');
    // Only update if it's the default "Select Coin" text, avoiding overwrite of selected value
    if (coinLabel && (coinLabel.textContent.includes('Select') || coinLabel.textContent.includes('सिक्का') || coinLabel.textContent.includes('Coin'))) {
        if (translations[currentLang].select_coin_placeholder) {
            coinLabel.textContent = translations[currentLang].select_coin_placeholder;
        }
    }

    const placeholderText = document.querySelector('.placeholder-content p');
    if (placeholderText && translations[currentLang].click_to_take) {
        placeholderText.textContent = translations[currentLang].click_to_take;
    }
}

// ============ TABS & NAVIGATION ============
function initializeNavigation() {
    // Tabs
    const tabUpload = document.getElementById('tab-upload');
    const tabTake = document.getElementById('tab-take');
    const contentUpload = document.getElementById('content-upload');
    const contentTake = document.getElementById('content-take');

    if (tabUpload && tabTake) {
        tabUpload.addEventListener('click', () => {
            tabUpload.classList.add('active');
            tabTake.classList.remove('active');
            contentUpload.classList.add('active');
            contentTake.classList.remove('active');
        });

        tabTake.addEventListener('click', () => {
            tabTake.classList.add('active');
            tabUpload.classList.remove('active');
            contentTake.classList.add('active');
            contentUpload.classList.remove('active');
        });
    }

    // Form Submission
    const patientForm = document.getElementById('patientForm');
    const analyzeBtn = document.getElementById('analyze-btn');
    const newAssessmentBtn = document.getElementById('new-assessment-btn');

    if (patientForm) {
        patientForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Collect patient data
            const formData = new FormData(patientForm);
            patientData = {
                age: parseInt(formData.get('age')),
                gender: parseInt(formData.get('gender')),
                weight: parseFloat(formData.get('weight')),
                height: parseFloat(formData.get('height')),
                physical_activity: parseFloat(formData.get('physical_activity')),
                genetic_risk: parseInt(formData.get('genetic_risk')),
                alcohol_intake: parseInt(formData.get('alcohol_intake')),
                smoking: parseInt(formData.get('smoking')),
                cancer_history: parseInt(formData.get('cancer_history'))
            };

            // Calculate BMI
            const heightInMeters = patientData.height / 100;
            patientData.bmi = patientData.weight / (heightInMeters * heightInMeters);

            goToPage(2);
        });
    }

    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', async () => {
            if (!lesionImageFile) {
                alert(currentLang === 'en' ? 'Please upload or capture a lesion image' : 'कृपया घाव की छवि अपलोड या कैप्चर करें');
                return;
            }
            if (!skinImageFile) {
                alert(currentLang === 'en' ? 'Please upload or capture a skin type image' : 'कृपया त्वचा प्रकार की छवि अपलोड या कैप्चर करें');
                return;
            }

            // Open ROI Modal instead of direct submit
            openROIModal();
        });
    }

    if (newAssessmentBtn) {
        newAssessmentBtn.addEventListener('click', () => {
            resetAssessment();
            goToPage(1);
        });
    }
}

function goToPage(pageNum) {
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    document.getElementById(`page-${pageNum}`).classList.add('active');
    currentPage = pageNum;
    window.scrollTo(0, 0);
}

function resetAssessment() {
    const patientForm = document.getElementById('patientForm');
    if (patientForm) patientForm.reset();
    patientData = {};
    lesionImageFile = null;
    skinImageFile = null;

    // Reset image previews
    resetImagePreview('lesion-preview-img');
    resetImagePreview('skin-preview-img');
    resetImagePreview('lesion-camera-preview-img');
    resetImagePreview('skin-camera-preview-img');

    // Reset UI states
    document.querySelectorAll('.placeholder-content').forEach(el => el.classList.remove('hidden'));
    document.querySelectorAll('img.hidden').forEach(el => el.classList.add('hidden'));
}

// ============ IMAGE HANDLING ============
function initializeImageHandling() {
    // Upload Areas
    const uploadLesionArea = document.getElementById('upload-lesion-area');
    const uploadSkinArea = document.getElementById('upload-skin-area');
    const lesionInput = document.getElementById('lesion_image');
    const skinInput = document.getElementById('skin_image');

    if (uploadLesionArea) {
        uploadLesionArea.addEventListener('click', () => lesionInput.click());
    }
    if (uploadSkinArea) {
        uploadSkinArea.addEventListener('click', () => skinInput.click());
    }

    // Inputs Change
    if (lesionInput) {
        lesionInput.addEventListener('change', (e) => {
            if (e.target.files[0]) {
                lesionImageFile = e.target.files[0];
                previewImage(e.target.files[0], 'upload-lesion-area', 'lesion-preview-img');
            }
        });
    }
    if (skinInput) {
        skinInput.addEventListener('change', (e) => {
            if (e.target.files[0]) {
                skinImageFile = e.target.files[0];
                previewImage(e.target.files[0], 'upload-skin-area', 'skin-preview-img');
            }
        });
    }

    // Camera Triggers
    const cameraLesionArea = document.getElementById('camera-lesion-area');
    const cameraSkinArea = document.getElementById('camera-skin-area');

    if (cameraLesionArea) {
        cameraLesionArea.addEventListener('click', () => {
            currentCameraTarget = 'lesion';
            openCamera();
        });
    }
    if (cameraSkinArea) {
        cameraSkinArea.addEventListener('click', () => {
            currentCameraTarget = 'skin';
            openCamera();
        });
    }

    // Coin Selection Logic - Custom Dropdown
    const coinDropdownToggle = document.getElementById('coin-dropdown-toggle');
    const coinMenu = document.getElementById('coin-menu');
    const coinOptions = document.querySelectorAll('.coin-option');
    const coinInput = document.getElementById('selected-coin-type');
    const selectedCoinLabel = document.getElementById('selected-coin-label');

    // Toggle Menu
    if (coinDropdownToggle && coinMenu) {
        coinDropdownToggle.addEventListener('click', (e) => {
            e.stopPropagation(); // Prevent closing immediately
            coinMenu.classList.toggle('hidden');
        });
    }

    // Close menu when clicking outside
    document.addEventListener('click', (e) => {
        if (coinMenu && !coinMenu.classList.contains('hidden') && !coinDropdownToggle.contains(e.target)) {
            coinMenu.classList.add('hidden');
        }
    });

    coinOptions.forEach(option => {
        option.addEventListener('click', () => {
            // Remove active class from all
            coinOptions.forEach(opt => opt.classList.remove('selected'));

            // Add to clicked
            option.classList.add('selected');

            // Update hidden input
            if (coinInput) {
                coinInput.value = option.dataset.coin;
                console.log("Selected coin:", coinInput.value);
            }

            // Update Toggle Display (Show Image + Text)
            if (coinDropdownToggle && selectedCoinLabel) {
                const imgSrc = option.dataset.img;
                const labelText = option.dataset.label;

                // Create HTML for selected state
                coinDropdownToggle.innerHTML = `
                    <div style="display:flex; align-items:center; gap:0.5rem;">
                        <img src="${imgSrc}" style="width:25px; height:25px; border-radius:50%; object-fit:contain;">
                        <span>${labelText}</span>
                    </div>
                 `;
            }

            // Close menu
            if (coinMenu) coinMenu.classList.add('hidden');
        });
    });
}

function previewImage(file, areaId, imgId) {
    const area = document.getElementById(areaId);
    const img = document.getElementById(imgId);
    const placeholder = area.querySelector('.placeholder-content');

    const reader = new FileReader();
    reader.onload = (e) => {
        img.src = e.target.result;
        img.classList.remove('hidden');
        placeholder.classList.add('hidden');
    };
    reader.readAsDataURL(file);
}

function resetImagePreview(imgId) {
    // Logic moved to resetAssessment for simplified UI reset
}

// ============ CAMERA ============
function initializeCamera() {
    const modal = document.getElementById('camera-modal');
    const closeBtn = document.getElementById('close-camera');
    const captureBtn = document.getElementById('take-photo-btn'); // Fixed ID mismatch
    const video = document.getElementById('camera-video');
    const canvas = document.getElementById('camera-canvas');

    if (closeBtn) closeBtn.addEventListener('click', closeCamera);

    if (captureBtn) {
        captureBtn.addEventListener('click', () => {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;

            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0);

            canvas.toBlob((blob) => {
                const file = new File([blob], `${currentCameraTarget}_image.jpg`, { type: 'image/jpeg' });

                if (currentCameraTarget === 'lesion') {
                    lesionImageFile = file;
                    // Update both upload and camera previews for consistency
                    previewImage(file, 'upload-lesion-area', 'lesion-preview-img');
                    previewImage(file, 'camera-lesion-area', 'lesion-camera-preview-img');
                } else {
                    skinImageFile = file;
                    previewImage(file, 'upload-skin-area', 'skin-preview-img');
                    previewImage(file, 'camera-skin-area', 'skin-camera-preview-img');
                }

                closeCamera();
            }, 'image/jpeg', 0.95);
        });
    }
}

// Helper functions for camera management
// Helper functions for camera management
async function startCamera() {
    const video = document.getElementById('camera-video');
    try {
        if (cameraStream) {
            cameraStream.getTracks().forEach(track => track.stop());
        }
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment', width: 1280, height: 720 }
        });
        video.srcObject = cameraStream;
    } catch (err) {
        console.error("Camera error:", err);
        alert(currentLang === 'en' ? 'Error accessing camera' : 'कैमरा एक्सेस करने में त्रुटि');
    }
}

async function openCamera() {
    const modal = document.getElementById('camera-modal');
    if (modal) {
        modal.classList.remove('hidden');
        await startCamera();

        // Show/Update Overlay if taking Lesion Image
        if (currentCameraTarget === 'lesion') {
            updateCoinOverlay();
        } else {
            const overlay = document.getElementById('coin-overlay');
            if (overlay) overlay.style.display = 'none';
        }
    }
}


function updateCoinOverlay() {
    const overlay = document.getElementById('coin-overlay');
    const circle = document.getElementById('overlay-circle');
    const text = document.getElementById('overlay-text');
    const coinInput = document.getElementById('selected-coin-type');

    if (!overlay || !circle || !text) return;

    // Default to ₹1 size if nothing selected
    let coinDiameterMm = 25; // Default ₹1

    if (coinInput && coinInput.value) {
        const val = coinInput.value;
        if (val.includes('₹10')) coinDiameterMm = 27;
        else if (val.includes('₹5')) coinDiameterMm = 23;
        else if (val.includes('₹2')) coinDiameterMm = 27;
        else if (val.includes('₹1')) coinDiameterMm = 25;
    }

    // Scale Factor: 6 pixels per mm
    const pixelsPerMm = 6;
    const sizePx = coinDiameterMm * pixelsPerMm;

    overlay.style.display = 'block';

    // Position Circle: 35% Left, Centered Vertically
    circle.style.width = `${sizePx}px`;
    circle.style.height = `${sizePx}px`;
    circle.style.left = `35%`;
    circle.style.top = `50%`;
    circle.style.transform = `translate(-50%, -50%)`;

    // Position Text: Below circle
    text.innerHTML = `Place ${coinInput.value || 'Coin'} (${coinDiameterMm}mm) here<br>Keep 10cm distance`;
    text.style.left = `35%`;
    text.style.top = `calc(50% + ${sizePx / 2 + 20}px)`;
    text.style.transform = `translate(-50%, 0)`;
}

function closeCamera() {
    const modal = document.getElementById('camera-modal');
    const video = document.getElementById('camera-video');

    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    video.srcObject = null;
    modal.classList.add('hidden');
}

// ============ BACKEND INTEGRATION ============
async function submitToBackend() {
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
        analyzeBtn.disabled = true;
        analyzeBtn.textContent = currentLang === 'en' ? 'ANALYZING...' : 'विश्लेषण हो रहा है...';
    }

    const formData = new FormData();

    // Add patient data
    formData.append('age', patientData.age);
    formData.append('gender', patientData.gender);
    formData.append('bmi', patientData.bmi.toFixed(2));
    formData.append('physical_activity', patientData.physical_activity);
    formData.append('alcohol_intake', patientData.alcohol_intake);
    formData.append('smoking', patientData.smoking);
    formData.append('genetic_risk', patientData.genetic_risk);
    formData.append('cancer_history', patientData.cancer_history);

    // Add images
    formData.append('lesion_image', lesionImageFile);
    formData.append('skin_image', skinImageFile);

    // Get coin type from hidden input
    const coinTypeInput = document.getElementById('selected-coin-type');
    formData.append('coin_type', coinTypeInput ? coinTypeInput.value : '');

    // Add ROI Data if available
    if (roiData.width > 0 && roiData.height > 0) {
        formData.append('roi_x', Math.round(roiData.x));
        formData.append('roi_y', Math.round(roiData.y));
        formData.append('roi_w', Math.round(roiData.width));
        formData.append('roi_h', Math.round(roiData.height));
    }

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`Server error: ${response.status} ${errorText}`);
        }

        const data = await response.json();

        if (data.error) {
            alert(`Analysis Error: ${data.error}`);
            return;
        }

        displayResults(data);
        goToPage(3);

    } catch (error) {
        console.error('Error:', error);
        alert(currentLang === 'en'
            ? `An error occurred: ${error.message}. Please check the console for details.`
            : `एक त्रुटि हुई: ${error.message}। कृपया विवरण के लिए कंसोल देखें।`);
    } finally {
        if (analyzeBtn) {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = translations[currentLang].analyze_btn;
        }
    }
}

// ============ DISPLAY RESULTS ============
function displayResults(data) {
    const riskPercentage = data.final_risk_percentage;

    // Update risk circle
    const circle = document.getElementById('risk-circle');
    const circumference = 2 * Math.PI * 85;
    const offset = circumference - (riskPercentage / 100) * circumference;
    // Set color based on risk
    let color = '#22C55E'; // Low
    let category = translations[currentLang].low_risk;

    if (riskPercentage >= 80) {
        color = '#DC2626'; // Critical
        category = translations[currentLang].critical_risk;
    } else if (riskPercentage >= 60) {
        color = '#F97316'; // High
        category = translations[currentLang].high_risk;
    } else if (riskPercentage >= 30) {
        color = '#FACC15'; // Moderate
        category = translations[currentLang].moderate_risk;
    }

    if (circle) {
        circle.style.strokeDasharray = `${circumference} ${circumference}`;
        circle.style.strokeDashoffset = offset;
        circle.style.stroke = color;
    }

    // Update text
    document.getElementById('risk-percentage').textContent = `${riskPercentage}%`;
    document.getElementById('risk-category').textContent = category;

    // Update detailed scores
    document.getElementById('image-risk').textContent = data.image_risk.toFixed(3);
    document.getElementById('clinical-risk').textContent = data.clinical_risk.toFixed(3);
    document.getElementById('skin-modifier').textContent = data.skin_type_modifier.toFixed(3);

    // Update Lesion Measurements (New)
    // --- NEW: ABCD Analysis ---
    if (data.lesion_analysis && data.lesion_analysis.found) {
        document.getElementById('lesion-size-card').style.display = 'block';

        // Check if we have a scale reference (coin detected)
        const hasScale = data.lesion_analysis.has_scale !== false; // Default to true if not specified

        if (hasScale) {
            // Show size measurements when coin reference is available
            document.getElementById('size-measurements').style.display = 'block';
            document.getElementById('no-scale-message').style.display = 'none';
            document.getElementById('lesion-width').textContent = data.lesion_analysis.width_mm + ' mm';
            document.getElementById('lesion-height').textContent = data.lesion_analysis.height_mm + ' mm';
            document.getElementById('lesion-area').textContent = data.lesion_analysis.area_mm2 + ' mm²';
        } else {
            // Hide size measurements and show warning when no coin reference
            document.getElementById('size-measurements').style.display = 'none';
            document.getElementById('no-scale-message').style.display = 'block';
        }

        // Mask Button Logic
        const maskBtn = document.getElementById('view-mask-btn');
        const maskContainer = document.getElementById('mask-container');
        const maskImg = document.getElementById('mask-img');

        // Annotated Image Logic
        if (data.lesion_analysis.annotated_image) {
            const annContainer = document.getElementById('annotated-lesion-container');
            const annImg = document.getElementById('annotated-lesion-img');
            annImg.src = data.lesion_analysis.annotated_image;
            annContainer.style.display = 'block';
        }

        if (data.lesion_analysis.mask_image) {
            maskImg.src = data.lesion_analysis.mask_image;
            maskBtn.style.display = 'block';

            // Force hide initially
            maskContainer.style.display = 'none';
            maskBtn.textContent = 'View Lesion Mask';

            // Direct assignment - simplest possible logic
            maskBtn.onclick = function () {
                // alert("Button Clicked!"); // Uncomment for debugging if needed
                if (maskContainer.style.display === 'none' || maskContainer.style.display === '') {
                    maskContainer.style.display = 'block';
                    this.textContent = 'Hide Lesion Mask';
                } else {
                    maskContainer.style.display = 'none';
                    this.textContent = 'View Lesion Mask';
                }
            };
        } else {
            console.log("No lesion mask available");
            maskBtn.style.display = 'none';
        }

    } else {
        document.getElementById('lesion-size-card').style.display = 'none';
    }

    // ABCD Analysis - Display independently of lesion size measurements
    if (data.lesion_analysis && data.lesion_analysis.abcd) {
        document.getElementById('abcd-card').style.display = 'block';

        // Display raw values
        document.getElementById('abcd-a').textContent = data.lesion_analysis.abcd.asymmetry;
        document.getElementById('abcd-b').textContent = data.lesion_analysis.abcd.border;
        document.getElementById('abcd-c').textContent = data.lesion_analysis.abcd.color;
        document.getElementById('abcd-d').textContent = data.lesion_analysis.abcd.diameter + ' mm';

        // Display percentages if available
        if (data.lesion_analysis.abcd_percentages) {
            const percentages = data.lesion_analysis.abcd_percentages;

            // Asymmetry
            document.getElementById('abcd-a-percent').textContent = percentages.asymmetry.toFixed(1) + '%';
            document.getElementById('abcd-a-progress').style.width = percentages.asymmetry + '%';

            // Border
            document.getElementById('abcd-b-percent').textContent = percentages.border.toFixed(1) + '%';
            document.getElementById('abcd-b-progress').style.width = percentages.border + '%';

            // Color
            document.getElementById('abcd-c-percent').textContent = percentages.color.toFixed(1) + '%';
            document.getElementById('abcd-c-progress').style.width = percentages.color + '%';

            // Diameter  
            document.getElementById('abcd-d-percent').textContent = percentages.diameter.toFixed(1) + '%';
            document.getElementById('abcd-d-progress').style.width = percentages.diameter + '%';
        }

        // Handle visualizations if available
        if (data.lesion_analysis.abcd_visualizations) {
            const viz = data.lesion_analysis.abcd_visualizations;

            // Asymmetry visualization
            if (viz.asymmetry_image) {
                const asymBtn = document.getElementById('view-asymmetry-viz-btn');
                const asymContainer = document.getElementById('asymmetry-viz-container');
                const asymImg = document.getElementById('asymmetry-viz-img');

                asymImg.src = viz.asymmetry_image;
                asymBtn.style.display = 'inline-block';

                asymBtn.onclick = function () {
                    if (asymContainer.style.display === 'none' || asymContainer.style.display === '') {
                        asymContainer.style.display = 'block';
                        this.textContent = 'Hide Asymmetry';
                    } else {
                        asymContainer.style.display = 'none';
                        this.textContent = 'View Asymmetry';
                    }
                };
            }

            // Diameter visualization
            if (viz.diameter_image) {
                const diamBtn = document.getElementById('view-diameter-viz-btn');
                const diamContainer = document.getElementById('diameter-viz-container');
                const diamImg = document.getElementById('diameter-viz-img');

                diamImg.src = viz.diameter_image;
                diamBtn.style.display = 'inline-block';

                diamBtn.onclick = function () {
                    if (diamContainer.style.display === 'none' || diamContainer.style.display === '') {
                        diamContainer.style.display = 'block';
                        this.textContent = 'Hide Diameter';
                    } else {
                        diamContainer.style.display = 'none';
                        this.textContent = 'View Diameter';
                    }
                };
            }

            // Composite visualization
            if (viz.composite_image) {
                const compBtn = document.getElementById('view-composite-viz-btn');
                const compContainer = document.getElementById('composite-viz-container');
                const compImg = document.getElementById('composite-viz-img');

                compImg.src = viz.composite_image;
                compBtn.style.display = 'inline-block';

                compBtn.onclick = function () {
                    if (compContainer.style.display === 'none' || compContainer.style.display === '') {
                        compContainer.style.display = 'block';
                        this.textContent = 'Hide All ABCD';
                    } else {
                        compContainer.style.display = 'none';
                        this.textContent = 'View All ABCD';
                    }
                };
            }
        }

        // Display ABCD Composite in the prominent "Signs of Melanoma" card
        if (data.lesion_analysis && data.lesion_analysis.abcd_visualizations && data.lesion_analysis.abcd_visualizations.composite_image) {
            const abcdSignsCard = document.getElementById('abcd-signs-card');
            const abcdCompositeImg = document.getElementById('abcd-composite-img');

            abcdCompositeImg.src = data.lesion_analysis.abcd_visualizations.composite_image;
            abcdSignsCard.style.display = 'block';
        }
    } else {
        document.getElementById('abcd-card').style.display = 'none';
        document.getElementById('abcd-signs-card').style.display = 'none';
    }
    // Update probabilities (Highest, Moderate, Low Logic)
    const probs = data.class_probabilities;

    // Map keys to full names
    const names = {
        'bcc': 'Basal Cell Carcinoma',
        'bkl': 'Benign Keratosis',
        'mel': 'Melanoma',
        'nv': 'Melanocytic Nevus',
        'vasc': 'Vascular Lesion',
        'akiec': 'Actinic Keratosis',
        'df': 'Dermatofibroma'
    };

    // Create array of objects and sort by probability descending
    let sortedProbs = Object.keys(probs).map(key => {
        return { key: key, name: names[key] || key.toUpperCase(), val: probs[key] };
    }).sort((a, b) => b.val - a.val);

    // Populate Highest Likelihood (1st)
    if (sortedProbs.length > 0) {
        document.getElementById('highest-prob-name').textContent = sortedProbs[0].name;
        document.getElementById('highest-prob-val').textContent = `(${(sortedProbs[0].val * 100).toFixed(1)}%)`;
    }

    // Populate Moderate Likelihood (2nd)
    if (sortedProbs.length > 1) {
        document.getElementById('moderate-prob-name').textContent = sortedProbs[1].name;
        document.getElementById('moderate-prob-val').textContent = `(${(sortedProbs[1].val * 100).toFixed(1)}%)`;
    }

    // Populate Low Likelihood (3rd or specific handling for Melanoma if critical)
    // Reference image shows Melanoma as "Low" even if 2.1%. 
    // Logic: Take the 3rd one.
    if (sortedProbs.length > 2) {
        document.getElementById('low-prob-name').textContent = sortedProbs[2].name;
        document.getElementById('low-prob-val').textContent = `(${(sortedProbs[2].val * 100).toFixed(1)}%)`;
    }

    // Update heatmap if available
    const heatmapCard = document.getElementById('heatmap-card');
    const heatmapImg = document.getElementById('heatmap-img');

    if (data.heatmap && heatmapCard && heatmapImg) {
        console.log("Displaying heatmap...");
        // Backend already adds "data:image/jpeg;base64," prefix
        heatmapImg.src = data.heatmap;
        heatmapCard.style.display = 'block';
        heatmapImg.style.display = 'block'; // Ensure image itself is visible
    } else {
        console.log("No heatmap data or elements missing");
        if (heatmapCard) heatmapCard.style.display = 'none';
    }
}

// ============ ROI SELECTION LOGIC ============
let roiData = { x: 0, y: 0, width: 0, height: 0 };
let isDraggingBox = false;
let activeHandle = null;
let startX, startY;
let initialBox = {};

function openROIModal() {
    const modal = document.getElementById('roi-modal');
    const img = document.getElementById('roi-image');
    const box = document.getElementById('roi-box');

    if (!lesionImageFile) return;

    const reader = new FileReader();
    reader.onload = (e) => {
        img.src = e.target.result;
        modal.classList.remove('hidden');

        // Reset Box Position (Center, 50% size)
        setTimeout(() => {
            const container = document.getElementById('roi-container');
            const cw = container.clientWidth;
            const ch = container.clientHeight;

            // Default 50% box
            box.style.width = '50%';
            box.style.height = '50%';
            box.style.top = '25%';
            box.style.left = '25%';
        }, 100);
    };
    reader.readAsDataURL(lesionImageFile);

    // Initialize Events
    initROIEvents();
}

function initROIEvents() {
    const box = document.getElementById('roi-box');
    const container = document.getElementById('roi-container');
    const handles = document.querySelectorAll('.roi-handle');
    const confirmBtn = document.getElementById('confirm-roi-btn');
    const cancelBtn = document.getElementById('cancel-roi-btn');

    // Box Dragging
    box.addEventListener('mousedown', startDragBox);
    box.addEventListener('touchstart', startDragBox, { passive: false });

    // Handle Resizing
    handles.forEach(handle => {
        handle.addEventListener('mousedown', (e) => startResize(e, handle.id));
        handle.addEventListener('touchstart', (e) => startResize(e, handle.id), { passive: false });
    });

    // Global Move/Up
    document.addEventListener('mousemove', handleMove);
    document.addEventListener('touchmove', handleMove, { passive: false });
    document.addEventListener('mouseup', endInteraction);
    document.addEventListener('touchend', endInteraction);

    confirmBtn.onclick = () => {
        calculateROI();
        document.getElementById('roi-modal').classList.add('hidden');
        submitToBackend();
    };

    cancelBtn.onclick = () => {
        document.getElementById('roi-modal').classList.add('hidden');
        // Reset or do nothing?
    };
}

function startDragBox(e) {
    if (e.target.classList.contains('roi-handle')) return; // Ignore handles
    isDraggingBox = true;
    const pt = getPoint(e);
    startX = pt.x;
    startY = pt.y;

    const box = document.getElementById('roi-box');
    initialBox = {
        left: box.offsetLeft,
        top: box.offsetTop,
        width: box.offsetWidth,
        height: box.offsetHeight
    };
    e.preventDefault();
}

function startResize(e, handleId) {
    activeHandle = handleId; // 'roi-handle-tl' or 'roi-handle-br'
    const pt = getPoint(e);
    startX = pt.x;
    startY = pt.y;
    e.stopPropagation(); // Stop box drag
    e.preventDefault();

    const box = document.getElementById('roi-box');
    initialBox = {
        left: box.offsetLeft,
        top: box.offsetTop,
        width: box.offsetWidth,
        height: box.offsetHeight
    };
}

function handleMove(e) {
    if (!isDraggingBox && !activeHandle) return;

    const pt = getPoint(e);
    const box = document.getElementById('roi-box');
    const container = document.getElementById('roi-container');
    const cw = container.clientWidth;
    const ch = container.clientHeight;

    if (isDraggingBox) {
        let dx = pt.x - startX;
        let dy = pt.y - startY;

        let newLeft = initialBox.left + dx;
        let newTop = initialBox.top + dy;

        // Constraint
        newLeft = Math.max(0, Math.min(newLeft, cw - initialBox.width));
        newTop = Math.max(0, Math.min(newTop, ch - initialBox.height));

        box.style.left = newLeft + 'px';
        box.style.top = newTop + 'px';
    }
    else if (activeHandle === 'roi-handle-br') {
        let dx = pt.x - startX;
        let dy = pt.y - startY;

        let newW = initialBox.width + dx;
        let newH = initialBox.height + dy;

        // Constraint min size
        if (newW > 20 && (initialBox.left + newW) <= cw) box.style.width = newW + 'px';
        if (newH > 20 && (initialBox.top + newH) <= ch) box.style.height = newH + 'px';
    }
    else if (activeHandle === 'roi-handle-tl') {
        let dx = pt.x - startX;
        let dy = pt.y - startY;

        let newLeft = initialBox.left + dx;
        let newTop = initialBox.top + dy;
        let newW = initialBox.width - dx;
        let newH = initialBox.height - dy;

        if (newW > 20 && newLeft >= 0) {
            box.style.left = newLeft + 'px';
            box.style.width = newW + 'px';
        }
        if (newH > 20 && newTop >= 0) {
            box.style.top = newTop + 'px';
            box.style.height = newH + 'px';
        }
    }

    e.preventDefault();
}

function endInteraction() {
    isDraggingBox = false;
    activeHandle = null;
}

function getPoint(e) {
    if (e.touches && e.touches.length > 0) return { x: e.touches[0].clientX, y: e.touches[0].clientY };
    return { x: e.clientX, y: e.clientY };
}

function calculateROI() {
    const box = document.getElementById('roi-box');
    const img = document.getElementById('roi-image');

    // Calculate scaling factor between displayed image and original image
    const displayW = img.width;
    const displayH = img.height;
    const naturalW = img.naturalWidth;
    const naturalH = img.naturalHeight;

    const scaleX = naturalW / displayW;
    const scaleY = naturalH / displayH;

    roiData = {
        x: box.offsetLeft * scaleX,
        y: box.offsetTop * scaleY,
        width: box.offsetWidth * scaleX,
        height: box.offsetHeight * scaleY
    };
    console.log("ROI Calculated:", roiData);
}
