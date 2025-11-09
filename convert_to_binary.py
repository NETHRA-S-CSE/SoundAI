# Convert ESC-50 multi-class models to binary classification (Harmful vs Not Harmful)
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

print("=" * 60)
print("🔄 Converting to Binary Classification")
print("   Harmful (Illegal Activities) vs Not Harmful (Natural Sounds)")
print("=" * 60)

# Load features and labels
print("\n📁 Loading features and labels...")
X = np.load("features/features.npy")
y_original = np.load("features/labels.npy")
print(f"✅ Loaded {X.shape[0]} samples with {X.shape[1]} features")

# Load metadata
meta = pd.read_csv("data/esc50.csv")
id_to_category = meta.drop_duplicates(subset=['target']).sort_values('target').set_index('target')['category'].to_dict()

# Define harmful vs not harmful categories for forest monitoring
harmful_categories = {
    # Human machinery/vehicles (illegal logging, poaching vehicles)
    'chainsaw', 'engine', 'car_horn', 'helicopter', 'airplane', 
    # Weapons/hunting
    'gunshot_gunfire',
    # Human activity indicators
    'glass_breaking', 'hand_saw', 'door_wood_knock', 'door_wood_creaks',
    'footsteps', 'laughing', 'sneezing', 'coughing', 'breathing', 
    'crying_baby', 'snoring', 'clapping', 'keyboard_typing', 'mouse_click',
    # Alarms/warnings
    'siren', 'church_bells', 'clock_alarm', 'fireworks',
    # Other machinery
    'train', 'vacuum_cleaner', 'washing_machine', 'can_opening',
    'drinking_sipping', 'brushing_teeth', 'toilet_flush', 'clock_tick'
}

not_harmful_categories = {
    # Wildlife/animals (natural forest sounds)
    'dog', 'rooster', 'pig', 'cow', 'frog', 'cat', 'hen', 'insects',
    'sheep', 'crow', 'crickets', 'chirping_birds',
    # Natural sounds
    'rain', 'sea_waves', 'thunderstorm', 'wind', 'water_drops', 
    'pouring_water', 'crackling_fire'
}

# Create binary mapping
print("\n🗂️ Creating binary classification mapping...")
binary_mapping = {}
for cat in harmful_categories:
    binary_mapping[cat] = 0  # Harmful
for cat in not_harmful_categories:
    binary_mapping[cat] = 1  # Not Harmful

# Convert labels
y_binary = np.array([binary_mapping.get(id_to_category.get(label, ''), 1) for label in y_original])

# Count samples
harmful_count = np.sum(y_binary == 0)
not_harmful_count = np.sum(y_binary == 1)

print(f"✅ Binary mapping created:")
print(f"   🚨 Harmful (Illegal Activity): {harmful_count} samples")
print(f"   ✅ Not Harmful (Natural Sound): {not_harmful_count} samples")

# Split data
print("\n✂️ Splitting data...")
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y_binary, test_size=0.3, stratify=y_binary, random_state=42
)
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.5, stratify=y_temp, random_state=42
)

print(f"   Training: {X_train.shape[0]} samples")
print(f"   Validation: {X_val.shape[0]} samples")
print(f"   Test: {X_test.shape[0]} samples")

# Train Random Forest for binary classification
print("\n🌲 Training Random Forest (Binary Classification)...")
rf_binary = RandomForestClassifier(
    n_estimators=200,
    max_depth=20,
    random_state=42,
    n_jobs=-1
)
rf_binary.fit(X_train, y_train)

y_pred_rf = rf_binary.predict(X_test)
acc_rf = accuracy_score(y_test, y_pred_rf)
print(f"✅ Random Forest Test Accuracy: {acc_rf:.4f} ({acc_rf*100:.2f}%)")

# Train SVM for binary classification
print("\n🎯 Training SVM (Binary Classification)...")
scaler_binary = StandardScaler()
X_train_scaled = scaler_binary.fit_transform(X_train)
X_test_scaled = scaler_binary.transform(X_test)

svm_binary = SVC(
    kernel='rbf',
    C=10,
    gamma='scale',
    random_state=42,
    probability=True
)
svm_binary.fit(X_train_scaled, y_train)

y_pred_svm = svm_binary.predict(X_test_scaled)
acc_svm = accuracy_score(y_test, y_pred_svm)
print(f"✅ SVM Test Accuracy: {acc_svm:.4f} ({acc_svm*100:.2f}%)")

# Classification report
print("\n📊 Detailed Classification Report:")
print("="*60)
print(classification_report(y_test, y_pred_rf, 
                          target_names=['Harmful (Illegal)', 'Not Harmful (Natural)'],
                          zero_division=0))

# Save binary models
print("\n💾 Saving binary classification models...")
joblib.dump(rf_binary, "models/rf_binary_model.joblib")
joblib.dump(svm_binary, "models/svm_binary_model.joblib")
joblib.dump(scaler_binary, "models/scaler_binary.joblib")
np.save("models/binary_mapping.npy", binary_mapping)

print("✅ Saved:")
print("   - models/rf_binary_model.joblib")
print("   - models/svm_binary_model.joblib")
print("   - models/scaler_binary.joblib")
print("   - models/binary_mapping.npy")

print("\n" + "="*60)
print("🎉 Binary Classification Models Ready!")
print("="*60)
print("\n📝 Usage:")
print("   Harmful (0) = Potential illegal activity detected")
print("   Not Harmful (1) = Natural forest sounds")
