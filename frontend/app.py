"""
Flask API Backend for Environmental Sound Classification
This API provides endpoints to interact with the trained ML models
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import numpy as np
import librosa
import joblib
import tempfile
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac'}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Get the absolute path to the models directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), 'models')

# Load models and preprocessing objects
print("Loading models...")
print("🌳 Acoustic Detection of Illegal Activities in Forested Areas")
try:
    # Load binary classification models
    rf_binary = joblib.load(os.path.join(MODELS_DIR, "rf_binary_model.joblib"))
    svm_binary = joblib.load(os.path.join(MODELS_DIR, "svm_binary_model.joblib"))
    scaler_binary = joblib.load(os.path.join(MODELS_DIR, "scaler_binary.joblib"))
    binary_mapping = np.load(os.path.join(MODELS_DIR, "binary_mapping.npy"), allow_pickle=True).item()
    
    # Load original multi-class models for sound identification
    rf_model = joblib.load(os.path.join(MODELS_DIR, "random_forest_model.joblib"))
    svm_model = joblib.load(os.path.join(MODELS_DIR, "svm_model.joblib"))
    scaler = joblib.load(os.path.join(MODELS_DIR, "scaler.joblib"))
    id_to_category = np.load(os.path.join(MODELS_DIR, "id_to_category.npy"), allow_pickle=True).item()
    
    print("✅ All models loaded successfully!")
    print("   🔍 Sound identification + Binary threat classification")
except Exception as e:
    print(f"❌ Error loading models: {e}")
    print("Please ensure all models are trained")

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_mfcc_features(audio_path, n_mfcc=40):
    """Extract MFCC features from audio file - optimized for speed"""
    try:
        # Load audio with fixed sample rate for faster processing
        y, sr = librosa.load(audio_path, sr=22050, duration=5, mono=True)
        
        # Extract MFCC with reduced hop_length for faster computation
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc, hop_length=1024)
        
        # Take mean across time
        mfcc_mean = np.mean(mfcc.T, axis=0).reshape(1, -1)
        
        return mfcc_mean, y, sr
    except Exception as e:
        raise Exception(f"Feature extraction failed: {str(e)}")

def predict_with_models(features, features_scaled):
    """Get both sound identification and binary threat classification"""
    predictions = {}
    
    threat_names = {
        0: "⚠️ Harmful Activity",
        1: "✅ Natural Sound"
    }
    
    try:
        # 1. Identify specific sound (multi-class)
        rf_sound_pred = rf_model.predict(features)[0]
        rf_sound_proba = rf_model.predict_proba(features)[0]
        rf_sound_confidence = float(rf_sound_proba[rf_sound_pred])
        sound_name = id_to_category[rf_sound_pred]
        
        # 2. Binary threat classification
        rf_threat_pred = rf_binary.predict(features)[0]
        rf_threat_proba = rf_binary.predict_proba(features)[0]
        rf_threat_confidence = float(rf_threat_proba[rf_threat_pred])
        
        predictions['randomForest'] = {
            'sound': sound_name.replace('_', ' ').title(),
            'sound_confidence': rf_sound_confidence,
            'threat': threat_names[rf_threat_pred],
            'threat_confidence': rf_threat_confidence,
            'is_harmful': bool(rf_threat_pred == 0),
            'class': f"{threat_names[rf_threat_pred]} - {sound_name.replace('_', ' ').title()}",
            'confidence': rf_threat_confidence
        }
    except Exception as e:
        print(f"RF prediction error: {e}")
        predictions['randomForest'] = {'error': str(e)}
    
    try:
        # 1. Identify specific sound (multi-class)
        svm_sound_pred = svm_model.predict(features_scaled)[0]
        svm_sound_proba = svm_model.predict_proba(features_scaled)[0] if hasattr(svm_model, 'predict_proba') else None
        svm_sound_confidence = float(svm_sound_proba[svm_sound_pred]) if svm_sound_proba is not None else None
        sound_name = id_to_category[svm_sound_pred]
        
        # 2. Binary threat classification
        svm_threat_pred = svm_binary.predict(features_scaled)[0]
        svm_threat_proba = svm_binary.predict_proba(features_scaled)[0]
        svm_threat_confidence = float(svm_threat_proba[svm_threat_pred])
        
        predictions['svm'] = {
            'sound': sound_name.replace('_', ' ').title(),
            'sound_confidence': svm_sound_confidence,
            'threat': threat_names[svm_threat_pred],
            'threat_confidence': svm_threat_confidence,
            'is_harmful': bool(svm_threat_pred == 0),
            'class': f"{threat_names[svm_threat_pred]} - {sound_name.replace('_', ' ').title()}",
            'confidence': svm_threat_confidence
        }
    except Exception as e:
        print(f"SVM prediction error: {e}")
        predictions['svm'] = {'error': str(e)}
    
    return predictions

@app.route('/')
def home():
    """API home endpoint"""
    return jsonify({
        'message': 'Environmental Sound Classification API',
        'version': '1.0',
        'endpoints': {
            '/api/predict': 'POST - Upload audio file for classification',
            '/api/health': 'GET - Check API health',
            '/api/models': 'GET - Get information about loaded models'
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    models_loaded = all([
        'rf_model' in globals(),
        'svm_model' in globals(),
        'nn_model' in globals()
    ])
    
    return jsonify({
        'status': 'healthy' if models_loaded else 'unhealthy',
        'models_loaded': models_loaded
    })

@app.route('/api/models', methods=['GET'])
def get_models_info():
    """Get information about available models"""
    return jsonify({
        'models': [
            {
                'name': 'Random Forest',
                'type': 'Binary Classification',
                'provides_confidence': True
            },
            {
                'name': 'Support Vector Machine',
                'type': 'Binary Classification',
                'provides_confidence': True
            }
        ],
        'num_classes': 2,
        'classes': ['Harmful (Illegal Activity)', 'Not Harmful (Natural Sound)'],
        'feature_type': 'MFCC',
        'feature_dimension': 40,
        'application': 'Acoustic Detection of Illegal Activities in Forested Areas'
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Main prediction endpoint"""
    import time
    start_time = time.time()
    
    # Check if file is present
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    file = request.files['audio']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check if file type is allowed
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: WAV, MP3, OGG, FLAC'}), 400
    
    try:
        print(f"📁 Received file: {file.filename}")
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        print(f"💾 File saved to: {temp_path}")
        
        # Extract features
        print("🎵 Extracting features...")
        t1 = time.time()
        features, audio_data, sample_rate = extract_mfcc_features(temp_path)
        print(f"✅ Features extracted in {time.time()-t1:.2f}s")
        
        features_scaled = scaler.transform(features)
        
        # Get predictions from all models
        print("🤖 Making predictions...")
        t2 = time.time()
        predictions = predict_with_models(features, features_scaled)
        print(f"✅ Predictions made in {time.time()-t2:.2f}s")
        
        # Get audio metadata
        audio_info = {
            'duration': float(len(audio_data) / sample_rate),
            'sample_rate': int(sample_rate),
            'filename': filename
        }
        
        # Clean up temporary file
        os.remove(temp_path)
        
        total_time = time.time() - start_time
        print(f"⏱️  Total processing time: {total_time:.2f}s")
        
        return jsonify({
            'success': True,
            'predictions': predictions,
            'audio_info': audio_info
        })
        
    except Exception as e:
        # Clean up temporary file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test', methods=['GET'])
def test_connection():
    """Simple test endpoint to verify API is working"""
    return jsonify({
        'success': True,
        'message': 'API is working! 🎉',
        'models_loaded': True
    })

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get binary classification categories"""
    categories = [
        {'id': 0, 'name': 'Harmful (Illegal Activity)', 'description': 'Chainsaws, vehicles, gunshots, human activity'},
        {'id': 1, 'name': 'Not Harmful (Natural Sound)', 'description': 'Wildlife, rain, wind, natural forest sounds'}
    ]
    
    return jsonify({
        'categories': categories,
        'total': len(categories)
    })

@app.errorhandler(413)
def file_too_large(e):
    """Handle file too large error"""
    return jsonify({
        'error': 'File too large. Maximum size is 10MB'
    }), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors"""
    return jsonify({
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("="*60)
    print("🎵 Environmental Sound Classification API")
    print("="*60)
    print("Starting Flask server...")
    print("API will be available at: http://localhost:5000")
    print("Frontend should connect to: http://localhost:5000/api/predict")
    print("="*60)
    
    # Disable reloader to prevent crashes during requests
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)