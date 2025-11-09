# Environmental Sound Classification - ESC-50 Dataset

A complete machine learning project for classifying environmental sounds using the ESC-50 dataset with multiple models including Random Forest, SVM, and Neural Networks.

## 📋 Project Overview

This project implements an end-to-end machine learning pipeline for environmental sound classification. It uses MFCC (Mel-Frequency Cepstral Coefficients) features extracted from audio files and trains three different models to classify sounds into 50 different categories.

## 🎯 Features

### Machine Learning
- **Audio Feature Extraction**: MFCC feature extraction from audio files
- **Multiple ML Models**: Random Forest, SVM, and Neural Network implementations
- **Model Comparison**: Side-by-side performance evaluation
- **Visualization**: Confusion matrices, MFCC spectrograms, training history plots
- **Model Persistence**: Save and load trained models
- **Inference Pipeline**: Predict on new audio files

### Web Interface ✨NEW
- **Interactive Web UI**: Beautiful, modern frontend built with HTML/CSS/JavaScript
- **Drag & Drop Upload**: Easy audio file upload with drag-and-drop support
- **Real-time Predictions**: Get instant predictions from all 3 models
- **Flask API Backend**: RESTful API for model inference
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Visual Feedback**: Confidence meters, waveform display, and animations

## 📊 Dataset

- **Name**: ESC-50 (Environmental Sound Classification - 50 categories)
- **Source**: [Kaggle - Environmental Sound Classification](https://www.kaggle.com/datasets/mmoreaux/environmental-sound-classification-50)
- **Samples**: 2,000 audio recordings (40 per class)
- **Duration**: 5 seconds per recording
- **Classes**: 50 different environmental sound categories
- **Format**: WAV audio files

### Sound Categories Include:
- Natural sounds (dog, rain, sea waves, thunderstorm, etc.)
- Human sounds (laughing, coughing, sneezing, breathing, etc.)
- Musical instruments (guitar, violin, piano, drums, etc.)
- Mechanical sounds (chainsaw, helicopter, engine, clock tick, etc.)
- And many more...

## 🛠️ Installation

### Requirements
```bash
pip install librosa soundfile scikit-learn matplotlib seaborn pandas numpy tqdm tensorflow joblib kaggle
```

### Kaggle API Setup
1. Create a Kaggle account at [kaggle.com](https://www.kaggle.com)
2. Go to Account Settings → API → Create New API Token
3. Download `kaggle.json`
4. Place it in `~/.kaggle/` (Linux/Mac) or `%USERPROFILE%\.kaggle\` (Windows)
5. Set permissions: `chmod 600 ~/.kaggle/kaggle.json` (Linux/Mac)

## 🚀 Usage

### Option 1: Run the Notebook (Train Models)

1. Open `AIML_Project_1 (2).ipynb` in Jupyter Notebook or VS Code
2. Run cells sequentially from top to bottom
3. The notebook will:
   - Download the dataset (if not present)
   - Extract MFCC features
   - Train three different models
   - Evaluate and compare performance
   - Save trained models

### Option 2: Use the Web Interface 🌐

1. **Start the Flask backend:**
```bash
cd frontend
pip install -r requirements.txt
python app.py
```

2. **Open the frontend:**
Open `frontend/index.html` in your browser or serve with:
```bash
python -m http.server 8000
```

3. **Use the application:**
   - Drag and drop audio files or click to upload
   - Click "Analyze Sound" to get predictions
   - View results from all 3 models with confidence scores

See `frontend/README.md` for detailed frontend documentation.

### Option 3: Command Line Inference

```bash
python predict.py path/to/audio.wav --model rf
python predict.py path/to/audio.wav --all  # All models
```

### Project Structure

```
AIML_Project/
│
├── AIML_Project_1 (2).ipynb    # Main notebook
├── README.md                    # This file
├── predict.py                   # CLI inference script
├── requirements.txt             # Python dependencies
├── QUICK_START.md              # Quick start guide
├── PROJECT_SUMMARY.md          # Project summary
│
├── frontend/                    # ✨ Web Interface
│   ├── index.html              # Main HTML page
│   ├── styles.css              # Styling
│   ├── script.js               # Frontend logic
│   ├── app.py                  # Flask API backend
│   ├── requirements.txt        # Frontend dependencies
│   └── README.md               # Frontend docs
│
├── data/                        # Dataset (created automatically)
│   ├── audio/                   # Audio files
│   └── esc50.csv               # Metadata
│
├── features/                    # Extracted features (created automatically)
│   ├── features.npy            # MFCC features
│   └── labels.npy              # Corresponding labels
│
└── models/                      # Trained models (created automatically)
    ├── random_forest_model.joblib
    ├── svm_model.joblib
    ├── neural_network_model.h5
    ├── scaler.joblib
    └── id_to_category.npy
```

## 🧠 Models

### 1. Random Forest Classifier
- **Type**: Ensemble Learning
- **Parameters**: 200 estimators, max depth 20
- **Advantages**: Robust, handles non-linear relationships well

### 2. Support Vector Machine (SVM)
- **Type**: Kernel-based Classifier
- **Kernel**: RBF (Radial Basis Function)
- **Features**: Scaled using StandardScaler
- **Advantages**: Effective in high-dimensional spaces

### 3. Neural Network
- **Architecture**: 
  - Input layer (40 features)
  - Dense layer (256 units, ReLU)
  - Dropout (0.3)
  - Dense layer (128 units, ReLU)
  - Dropout (0.3)
  - Dense layer (64 units, ReLU)
  - Dropout (0.2)
  - Output layer (50 units, Softmax)
- **Optimizer**: Adam
- **Loss**: Categorical Crossentropy
- **Callbacks**: Early stopping with patience=10

## 📈 Results

Models are evaluated on:
- **Test Accuracy**: Overall classification accuracy
- **Classification Report**: Precision, Recall, F1-Score per class
- **Confusion Matrix**: Visual representation of predictions

## 🔮 Inference

Use the trained models to predict new audio files:

```python
# Load and predict
predicted_class, confidence = predict_sound('path/to/audio.wav', model_type='rf')
print(f"Predicted: {predicted_class} (Confidence: {confidence:.2%})")
```

Model types:
- `'rf'` - Random Forest
- `'svm'` - Support Vector Machine
- `'nn'` - Neural Network

## 📝 Notebook Contents

1. **Setup & Installation**: Install required libraries
2. **Data Download**: Download ESC-50 dataset from Kaggle
3. **Data Exploration**: Explore dataset structure and classes
4. **Feature Extraction**: Extract MFCC features from audio files
5. **Data Preparation**: Split data into train/validation/test sets
6. **Model Training**: Train Random Forest, SVM, and Neural Network
7. **Model Comparison**: Compare performance across all models
8. **Model Saving**: Save trained models for later use
9. **Inference**: Predict on new audio files
10. **Project Summary**: Overview of results and artifacts

## 🎓 Learning Outcomes

- Audio signal processing with librosa
- Feature extraction (MFCC)
- Multi-class classification
- Model comparison and evaluation
- Deep learning with TensorFlow/Keras
- Model persistence and deployment

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements!

## 📄 License

This project is open source and available for educational purposes.

## 🙏 Acknowledgments

- ESC-50 dataset creators
- Librosa library developers
- Scikit-learn and TensorFlow teams

---

**Note**: Make sure you have sufficient disk space (~500MB) for the dataset and feature files.
