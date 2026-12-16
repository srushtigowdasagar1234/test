# Multi-Crop Disease Detection System - Design Document

## 1. System Architecture Overview

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Multi-Crop Disease Detection System              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────┐│
│  │   User       │    │   Upload     │    │   Model      │    │  UI    ││
│  │  Interface   │────│  Handler     │────│  Engine      │────│ Layer  ││
│  │ (Streamlit)  │    │              │    │              │    │        ││
│  └──────────────┘    └──────────────┘    └──────────────┘    └────────┘│
│                                                                         │
│                        ↓                                   ↓            │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────┐│
│  │ Image        │    │ Preprocessing│    │ Crop         │    │ Results││
│  │ Validation   │    │ (OpenCV)     │    │ Classifier   │    │ Display││
│  └──────────────┘    └──────────────┘    └──────────────┘    └────────┘│
│                                         ↓                               │
│                                ┌──────────────┐                         │
│                                │ Disease      │                         │
│                                │ Classifier   │                         │
│                                └──────────────┘                         │
│                                         ↓                               │
│                                ┌──────────────┐                         │
│                                │ Information  │                         │
│                                │ Database     │                         │
│                                └──────────────┘                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Data Flow (Step by Step)

**Step 1: User uploads an image**
- User drags and drops or selects an image file
- Image goes to upload handler

**Step 2: Image validation**
- Check if file is actually an image
- Verify file size is reasonable (< 5MB)
- Confirm image dimensions are acceptable

**Step 3: Image preprocessing**
- Resize image to 224x224 pixels (standard for ML models)
- Convert color format (BGR to RGB)
- Normalize pixel values (0-1 range)
- Add batch dimension for model input

**Step 4: Crop identification**
- Pre-trained model predicts which crop: Wheat, Rice, Maize, or Barley
- Model outputs probabilities for each crop type

**Step 5: Disease classification**
- Based on identified crop, relevant disease model activates
- Model predicts specific disease (or healthy status)
- Model outputs probabilities for disease classes

**Step 6: Results formatting**
- Combine crop and disease predictions
- Calculate final confidence scores
- Fetch disease information from database
- Format results for display

**Step 7: User interface display**
- Show crop type with confidence
- Show disease status and name
- Display symptoms and preventive measures
- Handle errors gracefully

---

## 2. Dataset Design

### 2.1 Dataset Structure

```
dataset/
│
├── train/                              # Training data (70%)
│   ├── wheat/
│   │   ├── healthy/
│   │   │   ├── wheat_healthy_001.jpg
│   │   │   ├── wheat_healthy_002.jpg
│   │   │   └── ... (100-200 images)
│   │   ├── rust/
│   │   │   ├── wheat_rust_001.jpg
│   │   │   ├── wheat_rust_002.jpg
│   │   │   └── ... (100-200 images)
│   │   └── powdery_mildew/
│   │       ├── wheat_powdery_001.jpg
│   │       └── ... (100-200 images)
│   │
│   ├── rice/
│   │   ├── healthy/
│   │   │   └── ... (100-200 images)
│   │   ├── blast/
│   │   │   └── ... (100-200 images)
│   │   └── brown_spot/
│   │       └── ... (100-200 images)
│   │
│   ├── maize/
│   │   ├── healthy/
│   │   │   └── ... (100-200 images)
│   │   ├── gray_leaf_spot/
│   │   │   └── ... (100-200 images)
│   │   └── northern_blight/
│   │       └── ... (100-200 images)
│   │
│   └── barley/
│       ├── healthy/
│       │   └── ... (100-200 images)
│       ├── net_blotch/
│       │   └── ... (100-200 images)
│       └── powdery_mildew/
│           └── ... (100-200 images)
│
├── validation/                         # Validation data (15%)
│   └── (same structure as train/)
│
└── test/                               # Test data (15%)
    └── (same structure as train/)
```

### 2.2 Why This Structure?

**Folder-based organization:**
- Easy to manage and understand
- Libraries automatically read labels from folder names
- Simple to add new crops or diseases
- Beginner-friendly approach

**Separate folders per disease:**
- Each disease class has its own folder
- Folder name = disease name (machine-readable label)
- Easy to count images per class

**Data split ratios:**
- 70% training: Model learns from this data
- 15% validation: Adjusts model during training to prevent overfitting
- 15% testing: Final evaluation on unseen data

### 2.3 Image Requirements

**File Format:** JPG, JPEG, PNG
**Resolution:** Minimum 200x200 pixels, maximum 4000x4000 pixels
**File Size:** Maximum 5MB per image
**Color Mode:** RGB (3 channels)

### 2.4 Data Augmentation Strategy

**Why Augment?** Real farm images vary in lighting, angle, and background. Augmentation creates "synthetic" variations to teach the model generalization.

**Augmentation Techniques:**

```
Original Image → [Augmentations]
│
├── Horizontal Flip → Left/Right mirror
├── Vertical Flip → Top/Bottom mirror
├── Rotation (±15°) → Tilted leaves
├── Zoom (90-110%) → Close-up/far-away leaves
├── Brightness (80-120%) → Different lighting
├── Contrast (90-110%) → Different camera quality
└── Random Crop (90%) → Different framing
```

**Implementation:**
- Apply during training only (not during prediction)
- Random combination for each image epoch
- Prevents model from memorizing specific images

---

## 3. Image Preprocessing Pipeline

### 3.1 Preprocessing Steps (Beginner-Friendly Explanation)

**Imagine you're teaching a child to identify different fruits:**

1. **Resize (Standardization)**
   - All images must be same size (224x224 pixels)
   - Like cutting all fruit photos to same尺寸 for a school project
   - Example: A huge tree photo and a small apple photo both become 224x224

2. **Color Format Conversion**
   - OpenCV reads images as BGR (Blue-Green-Red)
   - Most ML models expect RGB (Red-Green-Blue)
   - Like switching from "Blue first" to "Red first" in recipe instructions

3. **Pixel Value Normalization**
   - Original pixel values: 0-255 (0=black, 255=white)
   - Normalized values: 0.0-1.0
   - Like converting test scores from 0-100 to 0.0-1.0 for easier math
   - Makes model training more stable and faster

4. **Batch Dimension Addition**
   - Single image shape: (224, 224, 3)
   - Batch image shape: (1, 224, 224, 3)
   - Like preparing one test paper vs. a stack of test papers
   - Models expect batch input even for single prediction

### 3.2 Preprocessing Code Structure (Conceptual)

```python
def preprocess_image(image_path):
    # Step 1: Read the image
    image = cv2.imread(image_path)
    
    # Step 2: Convert BGR to RGB
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Step 3: Resize to 224x224
    image = cv2.resize(image, (224, 224))
    
    # Step 4: Normalize pixel values
    image = image / 255.0
    
    # Step 5: Add batch dimension
    image = np.expand_dims(image, axis=0)
    
    return image
```

### 3.3 Preprocessing Validation

**Before preprocessing:**
- Image size varies (100x100 to 4000x4000 pixels)
- Different color formats possible
- Pixel values: 0-255

**After preprocessing:**
- All images: 224x224x3 pixels exactly
- Consistent RGB format
- Pixel values: 0.0-1.0
- Ready for ML model input

---

## 4. Crop Identification Model

### 4.1 Model Architecture (Simple & Effective)

**Recommended: Transfer Learning with MobileNetV2**

```
Input Image (224x224x3)
        ↓
┌─────────────────────────────────────────┐
│  MobileNetV2 Base Model (Pre-trained)   │
│  - Already knows general image features │
│  - Trained on millions of images        │
│  - Acts as feature extractor            │
└─────────────────────────────────────────┘
        ↓
    Global Average Pooling
        ↓
    Dense Layer (128 neurons)
        ↓
    ReLU Activation
        ↓
    Dropout (0.3) → Prevents overfitting
        ↓
    Dense Layer (4 neurons) → Wheat, Rice, Maize, Barley
        ↓
    Softmax Activation → Probabilities
        ↓
Output: [Wheat_prob, Rice_prob, Maize_prob, Barley_prob]
```

### 4.2 Why Transfer Learning?

**Beginner-friendly explanation:**

Instead of teaching a child to recognize fruits from scratch:
- **From scratch:** Child sees 10,000 fruit photos, learns each detail slowly
- **Transfer learning:** Child already knows basic shapes/colors (pre-trained), just needs to learn fruit-specific differences

**Benefits:**
- Faster training (hours vs. days)
- Better accuracy with less data
- Less computational power needed
- Proven to work well for image tasks

### 4.3 Model Compilation

```python
# Loss function: Categorical Crossentropy (for multi-class classification)
# Optimizer: Adam (auto-adjusts learning rate)
# Metrics: Accuracy (percentage of correct predictions)

model.compile(
    loss='categorical_crossentropy',
    optimizer='adam',
    metrics=['accuracy']
)
```

### 4.4 Training Strategy

**Epochs:** 20-30 (number of times model sees entire dataset)
**Batch Size:** 32 (images processed before model updates)
**Learning Rate:** 0.001 (adjusts how much model learns per step)

**Callbacks (Auto-save features):**
- `ModelCheckpoint`: Saves best model during training
- `EarlyStopping`: Stops training if no improvement for 5 epochs
- `ReduceLROnPlateau`: Reduces learning rate if stuck

---

## 5. Disease Classification Model

### 5.1 Model Design Options

**Option A: Single Unified Model (RECOMMENDED for beginners)**

```
Input Image (224x224x3)
        ↓
┌─────────────────────────────────────────┐
│  MobileNetV2 Base Model                 │
│  (Shared feature extraction)            │
└─────────────────────────────────────────┘
        ↓
    Global Average Pooling
        ↓
    Dense Layer (256 neurons)
        ↓
    ReLU Activation
        ↓
    Dropout (0.5)
        ↓
    Dense Layer → Output Layer
        ↓
    Softmax
        ↓
Output: All classes combined (Wheat_healthy, Wheat_rust, Wheat_powdery, 
        Rice_healthy, Rice_blast, ..., Barley_powdery_mildew)
```

**Pros:**
- Single model to train and deploy
- Automatic crop-disease relationship learning
- Simpler code and maintenance
- Good for limited dataset size

**Cons:**
- Larger output layer (30-40 classes)
- May be slightly less accurate per class

**Option B: Two-Stage Model (Advanced)**

```
Stage 1: Crop Classifier (4 classes)
        ↓
    Crop identified: Wheat
        ↓
Stage 2: Wheat Disease Classifier (6 classes)
        ↓
Output: Wheat + Rust (or healthy)
```

**Pros:**
- Each model has fewer classes (easier learning)
- Potentially higher accuracy per model
- Can optimize each crop model separately

**Cons:**
- Must train 4+ models (Wheat, Rice, Maize, Barley + disease)
- More complex deployment
- Requires multiple prediction calls

**Recommendation:** Start with Option A (unified model). Switch to Option B if accuracy is insufficient.

### 5.2 Disease Classes per Crop

```
Total Disease Classes = 

Wheat:
├── Wheat_healthy
├── Wheat_rust
├── Wheat_powdery_mildew
├── Wheat_fusarium
└── Wheat_spot_blotch

Rice:
├── Rice_healthy
├── Rice_blast
├── Rice_brown_spot
├── Rice_bacterial_blight
└── Rice_sheath_rot

Maize:
├── Maize_healthy
├── Maize_gray_leaf_spot
├── Maize_northern_blight
├── Maize_rust
└── Maize_fusarium_rot

Barley:
├── Barley_healthy
├── Barley_net_blotch
├── Barley_spot_blotch
├── Barley_powdery_mildew
└── Barley_stripe_rust

Total: 24 disease classes
```

### 5.3 Model Architecture (Disease Classifier)

Same architecture as crop classifier, but:

- Output layer: 24 neurons (one per disease class)
- More dropout (0.5) due to more classes
- Potentially more training epochs
- Class weights to handle imbalanced datasets

---

## 6. Streamlit User Interface Design

### 6.1 Page Layout

**Sidebar Navigation:**
```
┌─────────┐
│ 🌾       │
│ Crops   │
├─────────┤
│ 📚 About │
├─────────┤
│ 💬 Help  │
└─────────┘
```

**Main Content Area:**
```
┌──────────────────────────────────────────────────────────────┐
│    🌾 Multi-Crop Disease Detection System                   │
│    Automatically identify crops and detect diseases         │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│              📸 Upload a leaf image                         │
│         (JPG, JPEG, PNG - Max 5MB)                          │
│                                                              │
│         [Drag & Drop Area or Browse Button]                 │
│                                                              │
│                     [Preview Image]                         │
│                                                              │
│                       [⚙️ Analyze]                          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 6.2 Result Display Section

**Success Case (Disease Detected):**
```
┌──────────────────────────────────────────────────────────────┐
│                    ✅ Analysis Complete                      │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  🌾 Identified Crop: Wheat                                  │
│     Confidence: 94%                                          │
│                                                              │
│  ⚠️  Disease: Rust (Leaf Rust)                              │
│     Confidence: 87%                                          │
│                                                              │
├──────────────────────────────────────────────────────────────┤
│                    📋 Disease Information                    │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  🔴 Symptoms:                                               │
│     • Orange or brown pustules on leaves                    │
│     • Yellow streaks on leaves                              │
│     • Premature leaf death                                  │
│     • Reduced grain yield                                   │
│                                                              │
│  🛡️  Preventive Measures:                                   │
│     • Use disease-resistant wheat varieties                 │
│     • Maintain proper plant spacing                         │
│     • Avoid overhead irrigation                             │
│     • Apply fungicide at first sign                         │
│     • Remove and destroy infected plants                    │
│                                                              │
│  💡 Treatment Options:                                       │
│     • Fungicide application                                 │
│     • Crop rotation                                         │
│     • Proper nitrogen management                            │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

**Success Case (Healthy Leaf):**
```
┌──────────────────────────────────────────────────────────────┐
│                    ✅ Analysis Complete                      │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  🌾 Identified Crop: Rice                                   │
│     Confidence: 91%                                          │
│                                                              │
│  🟢 Status: Healthy                                         │
│     Confidence: 93%                                          │
│                                                              │
├──────────────────────────────────────────────────────────────┤
│                    📋 Plant Care Tips                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  🌱 Current Status: Healthy                                 │
│     Your rice plant looks healthy and disease-free!         │
│                                                              │
│  💧 Care Recommendations:                                    │
│     • Maintain water depth of 2-5 cm                        │
│     • Apply balanced fertilizer (NPK)                       │
│     • Monitor for pests regularly                           │
│     • Practice crop rotation                                │
│                                                              │
│  📅 Next Checkup:                                           │
│     • Review in 7-10 days for early disease detection       │
│     • Watch for yellowing or spots                          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

**Error Case (Unsupported Image):**
```
┌──────────────────────────────────────────────────────────────┐
│                ⚠️  Unable to Analyze Image                   │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  The uploaded image does not appear to be a crop leaf.      │
│                                                              │
│  ✅ What works:                                              │
│     • Clear images of wheat, rice, maize, or barley leaves  │
│     • Good lighting conditions                                │
│     • Leaf-focused composition                              │
│                                                              │
│  ❌ What doesn't work:                                       │
│     • Images of whole plants (not just leaves)              │
│     • Images with heavy shadows or glare                    │
│     • Images of other crops or objects                      │
│     • Blurry or low-quality images                          │
│                                                              │
│  💡 Tips for better results:                                 │
│     • Use natural daylight when possible                    │
│     • Fill the frame with the leaf                          │
│     • Keep the camera steady                                │
│     • Avoid busy backgrounds                                │
│                                                              │
│                     [🔄 Try Another Image]                   │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 6.3 Streamlit Components

**Upload Component:**
```python
uploaded_file = st.file_uploader(
    "Choose a leaf image...",
    type=['jpg', 'jpeg', 'png'],
    accept_multiple_files=False,
    help="Supported formats: JPG, JPEG, PNG (Max 5MB)"
)
```

**Image Preview:**
```python
if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Leaf", use_column_width=True)
```

**Analysis Button:**
```python
if st.button("🔍 Analyze Image", type="primary"):
    with st.spinner("Analyzing image..."):
        # Run prediction
```

**Loading Indicator:**
```python
with st.spinner("Identifying crop..."):
    crop_prediction = model.predict_crop(image)
    
with st.spinner("Checking for diseases..."):
    disease_prediction = model.predict_disease(image, crop)
```

**Confidence Display:**
```python
st.metric("Crop Confidence", f"{crop_confidence:.1%}")
st.metric("Disease Confidence", f"{disease_confidence:.1%}")
```

---

## 7. Integration of All Components

### 7.1 Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          Main Application Flow                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  1. User opens Streamlit app                                          │
│     ↓                                                                   │
│  2. Streamlit UI displays upload area                                 │
│     ↓                                                                   │
│  3. User uploads image → UploadHandler processes                      │
│     ↓                                                                   │
│  4. ImageValidator checks: file format, size, content                 │
│     ↓                                                                   │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  Validation Success?                                            │   │
│  │  ├─ Yes → Preprocessor resizes, normalizes image               │   │
│  │  └─ No  → Error handler shows friendly message                 │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│     ↓                                                                   │
│  5. CropClassifier model predicts crop type                           │
│     Output: Wheat/Rice/Maize/Barley + confidence                      │
│     ↓                                                                   │
│  6. DiseaseClassifier model predicts disease                          │
│     Input: Image + Identified Crop                                    │
│     Output: Disease name + confidence                                 │
│     ↓                                                                   │
│  7. InformationRetriever fetches disease data from JSON files         │
│     ↓                                                                   │
│  8. ResultFormatter combines all data for display                     │
│     ↓                                                                   │
│  9. Streamlit UI renders results in structured layout                 │
│     ↓                                                                   │
│  10. User sees crop ID, disease status, symptoms, precautions         │
│     ↓                                                                   │
│  11. User can: upload new image, reset, or get help                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 7.2 File Organization for Integration

```
Multi_Crop_Disease_Detection/
│
├── app.py                                    # Main Streamlit entry point
│   ├── load_models()                        # Loads ML models at startup
│   ├── preprocess_image()                   # Image preprocessing
│   ├── predict_crop()                       # Crop identification
│   ├── predict_disease()                    # Disease detection
│   ├── get_disease_info()                   # Fetch disease data
│   ├── display_results()                    # UI rendering
│   └── main()                               # Streamlit app main function
│
├── models/
│   ├── __init__.py
│   ├── crop_classifier.py                   # Crop model wrapper
│   │   ├── load_model()
│   │   ├── predict()
│   │   └── get_crop_names()
│   │
│   └── disease_classifier.py                # Disease model wrapper
│       ├── load_model()
│       ├── predict()
│       └── get_disease_names()
│
├── preprocessing/
│   ├── __init__.py
│   └── image_processor.py                   # Image preprocessing functions
│       ├── resize_image()
│       ├── normalize_pixels()
│       └── prepare_for_model()
│
├── data/
│   ├── crop_diseases.json                   # Disease information database
│   │   ├── wheat: {name, symptoms, prevention, treatment}
│   │   ├── rice: {...}
│   │   └── maize: {...}
│   │   └── barley: {...}
│   │
│   └── disease_names.txt                    # Class labels in order
│
├── utils/
│   ├── __init__.py
│   ├── image_validator.py                   # Upload validation
│   │   ├── validate_file_format()
│   │   ├── validate_file_size()
│   │   └── validate_image_content()
│   │
│   └── result_formatter.py                  # Results formatting
│       ├── format_crop_result()
│       ├── format_disease_result()
│       └── generate_display_text()
│
├── config/
│   ├── __init__.py
│   └── settings.py                          # Configuration constants
│       ├── IMAGE_SIZE = (224, 224)
│       ├── MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
│       ├── CONFIDENCE_THRESHOLD = 0.7
│       └── SUPPORTED_CROPS = ['wheat', 'rice', 'maize', 'barley']
│
├── requirements.txt                         # Python dependencies
├── README.md                                # Project documentation
└── dataset/                                 # Training data (can be external)
```

### 7.3 Code Integration Flow

**Main Application Structure:**

```python
# app.py - Main entry point
import streamlit as st
from models.crop_classifier import CropClassifier
from models.disease_classifier import DiseaseClassifier
from preprocessing.image_processor import preprocess_image
from utils.image_validator import validate_upload
from utils.result_formatter import format_results

# Initialize models once (not on every prediction)
crop_model = CropClassifier("models/crop_model.h5")
disease_model = DiseaseClassifier("models/disease_model.h5")

def main():
    st.title("🌾 Multi-Crop Disease Detection")
    
    # 1. Upload section
    uploaded_file = st.file_uploader("Choose a leaf image...", ...)
    
    if uploaded_file is not None:
        # 2. Validate upload
        is_valid, error_message = validate_upload(uploaded_file)
        
        if is_valid:
            # 3. Display preview
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            # 4. Analyze button
            if st.button("Analyze Image", type="primary"):
                # 5. Preprocess
                processed_image = preprocess_image(image)
                
                # 6. Crop identification
                with st.spinner("Identifying crop..."):
                    crop_result = crop_model.predict(processed_image)
                
                # 7. Disease detection
                with st.spinner("Checking for diseases..."):
                    disease_result = disease_model.predict(
                        processed_image, 
                        crop_result['crop_type']
                    )
                
                # 8. Fetch disease info
                disease_info = get_disease_info(
                    crop_result['crop_type'],
                    disease_result['disease']
                )
                
                # 9. Display results
                format_results(crop_result, disease_result, disease_info)
        else:
            st.error(error_message)

if __name__ == "__main__":
    main()
```

### 7.4 Model Loading Strategy

**Optimization for beginners:**

```python
# Load models ONCE when app starts, not on every prediction

class ModelManager:
    def __init__(self):
        self.crop_model = None
        self.disease_model = None
        self.is_loaded = False
    
    def load_all_models(self):
        """Load models once at startup"""
        print("Loading models...")
        self.crop_model = load_keras_model('models/crop_model.h5')
        self.disease_model = load_keras_model('models/disease_model.h5')
        self.is_loaded = True
        print("Models loaded successfully!")
    
    def predict_crop(self, image):
        """Predict crop type"""
        if not self.is_loaded:
            self.load_all_models()
        return self.crop_model.predict(image)
    
    def predict_disease(self, image, crop_type):
        """Predict disease based on crop"""
        if not self.is_loaded:
            self.load_all_models()
        return self.disease_model.predict(image, crop_type)

# Create global model manager
model_manager = ModelManager()
```

### 7.5 Error Handling Integration

```python
# In app.py, wrap predictions with error handling

try:
    crop_result = model_manager.predict_crop(processed_image)
except Exception as e:
    st.error("Error identifying crop. Please try a clearer image.")
    log_error(e)  # Log for debugging
    return

try:
    disease_result = model_manager.predict_disease(processed_image, crop_result)
except Exception as e:
    st.error("Error detecting disease. Crop identified, but disease check failed.")
    log_error(e)
    return

# Check confidence thresholds
if crop_result['confidence'] < 0.7:
    st.warning(f"Low confidence crop identification ({crop_result['confidence']:.1%}). Results may be inaccurate.")
```

---

## 8. Database Structure for Disease Information

### 8.1 JSON Structure (human-readable)

```json
{
  "wheat": {
    "common_name": "Wheat",
    "scientific_name": "Triticum aestivum",
    "diseases": {
      "healthy": {
        "name": "Healthy",
        "description": "No signs of disease detected. The wheat leaf appears healthy.",
        "symptoms": "None - plant looks healthy with green, intact leaves.",
        "prevention": [
          "Use disease-resistant wheat varieties",
          "Practice crop rotation",
          "Maintain proper plant spacing",
          "Avoid overhead irrigation"
        ],
        "treatment": [
          "Continue regular monitoring",
          "Maintain balanced fertilization",
          "Practice good field hygiene"
        ]
      },
      "rust": {
        "name": "Rust (Leaf Rust)",
        "scientific_name": "Puccinia triticina",
        "description": "A common fungal disease causing orange pustules on wheat leaves.",
        "symptoms": [
          "Small, reddish-brown pustules on leaves",
          "Yellow streaks on leaves",
          "Premature leaf drying and breaking",
          "Reduced grain yield and quality"
        ],
        "prevention": [
          "Plant resistant varieties (Lr genes)",
          "Avoid late planting",
          "Remove volunteer wheat plants",
          "Maintain proper nitrogen levels"
        ],
        "treatment": [
          "Apply triazole fungicides (e.g., tebuconazole)",
          "Use strobilurin fungicides (e.g., azoxystrobin)",
          "Combine fungicides with resistant varieties",
          "Spray at first sign of disease"
        ]
      },
      "powdery_mildew": {
        "name": "Powdery Mildew",
        "scientific_name": "Blumeria graminis",
        "description": "Fungal disease causing white powdery growth on leaves.",
        "symptoms": [
          "White powdery spots on leaf surface",
          "Leaf yellowing and premature death",
          "Stunted growth",
          "Reduced grain filling"
        ],
        "prevention": [
          "Avoid high nitrogen fertilizers",
          "Ensure good air circulation",
          "Use resistant varieties (Pm genes)",
          "Practice deep plowing of crop residue"
        ],
        "treatment": [
          "Apply sulfur-based fungicides",
          "Use triazole fungicides",
          "Remove heavily infected leaves",
          "Reduce humidity around plants"
        ]
      }
    }
  },
  
  "rice": {
    "common_name": "Rice",
    "scientific_name": "Oryza sativa",
    "diseases": {
      "healthy": {...},
      "blast": {...},
      "brown_spot": {...}
    }
  },
  
  "maize": {
    "common_name": "Maize (Corn)",
    "scientific_name": "Zea mays",
    "diseases": {
      "healthy": {...},
      "gray_leaf_spot": {...}
    }
  },
  
  "barley": {
    "common_name": "Barley",
    "scientific_name": "Hordeum vulgare",
    "diseases": {
      "healthy": {...},
      "net_blotch": {...}
    }
  }
}
```

### 8.2 Database Access Functions

```python
# data/disease_database.py

import json
import os

class DiseaseDatabase:
    def __init__(self, json_path='data/crop_diseases.json'):
        self.data = self._load_database(json_path)
    
    def _load_database(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_crop_info(self, crop_name):
        """Get information about a crop"""
        return self.data.get(crop_name.lower(), None)
    
    def get_disease_info(self, crop_name, disease_key):
        """Get specific disease information"""
        crop_info = self.get_crop_info(crop_name)
        if crop_info and disease_key in crop_info['diseases']:
            return crop_info['diseases'][disease_key]
        return None
    
    def get_all_diseases_for_crop(self, crop_name):
        """Get list of all diseases for a crop"""
        crop_info = self.get_crop_info(crop_name)
        if crop_info:
            return list(crop_info['diseases'].keys())
        return []
```

---

## 9. Testing Strategy

### 9.1 Unit Tests (per component)

**Image Validator Tests:**
- ✅ Accept valid JPG, JPEG, PNG files
- ✅ Reject non-image files (PDF, TXT)
- ✅ Reject files > 5MB
- ✅ Reject corrupted image files

**Preprocessor Tests:**
- ✅ Resize any input to 224x224
- ✅ Convert to RGB format
- ✅ Normalize pixel values to 0-1
- ✅ Add batch dimension

**Model Tests:**
- ✅ Load model without errors
- ✅ Predict crop type for known images
- ✅ Predict disease for known images
- ✅ Return confidence scores

### 9.2 Integration Tests

**Complete Workflow:**
- ✅ Upload valid wheat image → Detect wheat rust
- ✅ Upload valid rice image → Detect rice blast
- ✅ Upload valid maize image → Detect maize healthy
- ✅ Upload valid barley image → Detect barley net blotch

**Error Handling:**
- ✅ Upload PDF file → Show error message
- ✅ Upload non-leaf image → Show error message
- ✅ Upload corrupted image → Show error message

### 9.3 Manual Testing Checklist

**Test with Real Images:**
- [ ] Wheat leaf with rust symptoms
- [ ] Wheat healthy leaf
- [ ] Rice leaf with blast symptoms
- [ ] Rice healthy leaf
- [ ] Maize leaf with gray spot
- [ ] Maize healthy leaf
- [ ] Barley leaf with net blotch
- [ ] Barley healthy leaf

**Edge Cases:**
- [ ] Partial leaf (not whole leaf)
- [ ] Multiple leaves in image
- [ ] Leaf with insects
- [ ] Leaf in non-optimal lighting
- [ ] Low resolution leaf image

---

## 10. Performance Expectations

| Component | Expected Time | Notes |
|-----------|--------------|-------|
| Image upload | < 2 seconds | User action + network |
| Validation | < 0.5 seconds | File format check |
| Preprocessing | < 0.5 seconds | Resize, normalize |
| Crop prediction | < 2 seconds | Single image |
| Disease prediction | < 2 seconds | Single image |
| Info retrieval | < 0.5 seconds | JSON lookup |
| UI rendering | < 0.5 seconds | Streamlit update |
| **Total** | **< 6 seconds** | Excluding upload |

---

## 11. Deployment Considerations

### 11.1 Local Development
- Run: `streamlit run app.py`
- Access: `http://localhost:8501`
- Requirements: Python, Streamlit, TensorFlow

### 11.2 Production Options
- **Streamlit Cloud** (easiest for beginners)
- **Heroku** (moderate difficulty)
- **Docker container** (advanced)
- **Local server** (for specific users)

### 11.3 Model Optimization for Deployment

**Reduce model size:**
- Apply model quantization (8-bit integers)
- Prune unnecessary connections
- Use efficient architectures (MobileNet instead of ResNet)

**Speed optimization:**
- Use GPU for prediction (if available)
- Batch predictions
- Cache frequent operations

---

## 12. Success Metrics

**Technical Success:**
- Model accuracy > 80% on test images
- Crop identification success rate > 85%
- Disease detection success rate > 80%
- Inference time < 5 seconds
- Zero crashes on valid inputs

**User Experience Success:**
- Easy to use (no training required)
- Clear error messages
- Fast response time
- Mobile-friendly interface
- Accurate, actionable results

---

## Next Steps

After this design phase, you'll implement:

1. **Setup Phase:** Install dependencies, create project structure
2. **Model Training Phase:** Train crop and disease models
3. **Interface Development:** Build Streamlit UI components
4. **Integration Phase:** Connect models with UI
5. **Testing Phase:** Test all scenarios
6. **Deployment Phase:** Make application accessible

Would you like me to proceed with the implementation, or would you like to modify any part of this design?