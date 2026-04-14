"""
Machine Learning Classifier for Kos Suitability Classification.
Uses KNN (K-Nearest Neighbor) algorithm from Scikit-learn.
Falls back to rule-based classification if ML model is not trained.
"""
import os
import pickle
import numpy as np

try:
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import MinMaxScaler
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'knn_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'scaler.pkl')

# Classification labels
CLASSES = {
    1: 'Sangat Sesuai',
    2: 'Sesuai',
    3: 'Cukup Sesuai',
    4: 'Kurang Sesuai',
    5: 'Tidak Sesuai'
}

COLORS = {
    1: '#006400',
    2: '#90EE90',
    3: '#FFD700',
    4: '#FFA500',
    5: '#FF0000'
}


def generate_training_data():
    """
    Generate synthetic training data based on domain knowledge.
    Features: [harga_sewa_normalized, jarak_normalized, fasilitas_normalized, keamanan_normalized]
    Labels: 1-5 (kelas kesesuaian)
    """
    np.random.seed(42)
    X = []
    y = []

    # Kelas 1: Sangat Sesuai (harga rendah, dekat, fasilitas tinggi, aman)
    for _ in range(30):
        X.append([
            np.random.uniform(500000, 900000),    # harga rendah
            np.random.uniform(0.1, 0.8),          # sangat dekat
            np.random.uniform(7, 10),             # fasilitas lengkap
            np.random.uniform(4, 5)               # sangat aman
        ])
        y.append(1)

    # Kelas 2: Sesuai
    for _ in range(30):
        X.append([
            np.random.uniform(800000, 1300000),
            np.random.uniform(0.5, 1.5),
            np.random.uniform(6, 8),
            np.random.uniform(3, 5)
        ])
        y.append(2)

    # Kelas 3: Cukup Sesuai
    for _ in range(30):
        X.append([
            np.random.uniform(1000000, 1800000),
            np.random.uniform(1.0, 2.5),
            np.random.uniform(4, 7),
            np.random.uniform(2, 4)
        ])
        y.append(3)

    # Kelas 4: Kurang Sesuai
    for _ in range(30):
        X.append([
            np.random.uniform(1500000, 2500000),
            np.random.uniform(2.0, 3.5),
            np.random.uniform(2, 5),
            np.random.uniform(1, 3)
        ])
        y.append(4)

    # Kelas 5: Tidak Sesuai
    for _ in range(30):
        X.append([
            np.random.uniform(2000000, 3000000),
            np.random.uniform(3.0, 5.0),
            np.random.uniform(1, 3),
            np.random.uniform(1, 2)
        ])
        y.append(5)

    return np.array(X), np.array(y)


def train_model():
    """Train KNN model with synthetic data."""
    if not ML_AVAILABLE:
        print("Scikit-learn not available. Using rule-based classification.")
        return False

    X, y = generate_training_data()

    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    knn = KNeighborsClassifier(n_neighbors=5, weights='distance')
    knn.fit(X_scaled, y)

    # Save model
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(knn, f)
    with open(SCALER_PATH, 'wb') as f:
        pickle.dump(scaler, f)

    print("KNN model trained and saved successfully!")
    return True


def predict_class(harga_sewa, jarak_kampus, fasilitas, keamanan):
    """
    Predict kos suitability class using KNN model.
    Falls back to rule-based if model not available.
    """
    if ML_AVAILABLE and os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                knn = pickle.load(f)
            with open(SCALER_PATH, 'rb') as f:
                scaler = pickle.load(f)

            X_new = np.array([[harga_sewa, jarak_kampus, fasilitas, keamanan]])
            X_scaled = scaler.transform(X_new)
            prediction = knn.predict(X_scaled)[0]

            return {
                'class': int(prediction),
                'label': CLASSES.get(int(prediction), 'Unknown'),
                'color': COLORS.get(int(prediction), '#808080'),
                'method': 'KNN (Machine Learning)'
            }
        except Exception as e:
            print(f"ML prediction error: {e}")

    # Fallback: rule-based classification
    return rule_based_classify(harga_sewa, jarak_kampus, fasilitas, keamanan)


def rule_based_classify(harga_sewa, jarak_kampus, fasilitas, keamanan):
    """Rule-based classification as fallback."""
    score = 0

    # Harga (cost - lower is better)
    if harga_sewa <= 700000:
        score += 30
    elif harga_sewa <= 1000000:
        score += 22
    elif harga_sewa <= 1500000:
        score += 15
    elif harga_sewa <= 2000000:
        score += 8
    else:
        score += 2

    # Jarak (cost - closer is better)
    if jarak_kampus <= 0.5:
        score += 30
    elif jarak_kampus <= 1.0:
        score += 22
    elif jarak_kampus <= 2.0:
        score += 15
    elif jarak_kampus <= 3.0:
        score += 8
    else:
        score += 2

    # Fasilitas (benefit - higher is better)
    if fasilitas >= 8:
        score += 25
    elif fasilitas >= 6:
        score += 18
    elif fasilitas >= 4:
        score += 12
    elif fasilitas >= 2:
        score += 6
    else:
        score += 2

    # Keamanan (benefit - higher is better)
    if keamanan >= 4:
        score += 15
    elif keamanan >= 3:
        score += 10
    elif keamanan >= 2:
        score += 5
    else:
        score += 2

    # Convert score to class (max score = 100)
    if score >= 80:
        cls = 1
    elif score >= 60:
        cls = 2
    elif score >= 40:
        cls = 3
    elif score >= 20:
        cls = 4
    else:
        cls = 5

    return {
        'class': cls,
        'label': CLASSES[cls],
        'color': COLORS[cls],
        'method': 'Rule-based Classification'
    }


def classify_batch(kos_list):
    """Classify a batch of kos data."""
    results = []
    for kos in kos_list:
        prediction = predict_class(
            kos['harga_sewa'],
            kos['jarak_kampus'],
            kos.get('fasilitas_score', kos.get('fasilitas', 5)),
            kos.get('keamanan_score', kos.get('keamanan', 3))
        )
        results.append({
            'id': kos['id'],
            'nama': kos['nama'],
            'prediction': prediction
        })
    return results


# Auto-train on import if model doesn't exist
if ML_AVAILABLE and not os.path.exists(MODEL_PATH):
    train_model()
