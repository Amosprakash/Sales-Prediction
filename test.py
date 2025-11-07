from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
import logging
import os
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from pathlib import Path
from functools import lru_cache
from datetime import datetime

# Configuration
class Config:
    BASE_DIR = Path(__file__).parent.absolute()
    EXCEL_DIR = BASE_DIR / 'excel'
    MODEL_DIR = BASE_DIR / 'models'
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', 3000))

    # Model hyperparameters
    RF_N_ESTIMATORS = 100
    RF_MAX_DEPTH = 10
    RF_MIN_SAMPLES_SPLIT = 5
    RF_MIN_SAMPLES_LEAF = 2

    @classmethod
    def ensure_directories(cls):
        """Ensure required directories exist"""
        cls.MODEL_DIR.mkdir(exist_ok=True)
        cls.EXCEL_DIR.mkdir(exist_ok=True)

# Initialize Flask app
app = Flask(__name__)
CORS(app)
Config.ensure_directories()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Model cache to avoid reloading from disk
model_cache = {}

def get_model_path(model_type):
    """Get the path for a model file"""
    return Config.MODEL_DIR / f'model_{model_type.lower()}.pkl'

def get_data_path(model_type):
    """Get the path for a data file"""
    return Config.EXCEL_DIR / f'{model_type}.xlsx'

@lru_cache(maxsize=2)
def load_model_cached(model_type):
    """Load model with caching"""
    model_path = get_model_path(model_type)
    if not model_path.is_file():
        raise FileNotFoundError(f"Model file for {model_type} doesn't exist. Please train the model first.")

    # Check if we need to reload from disk
    cache_key = f"{model_type}_{model_path.stat().st_mtime}"

    if cache_key not in model_cache:
        logger.info(f"Loading {model_type} model from disk")
        model_cache[cache_key] = joblib.load(model_path)

    return model_cache[cache_key]

def validate_data(df, required_columns, target_column='Status'):
    """Validate input data"""
    if df.empty:
        raise ValueError("Dataset is empty")

    missing_columns = set(required_columns + [target_column]) - set(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # Check for missing values
    if df[required_columns + [target_column]].isnull().any().any():
        logger.warning("Dataset contains missing values. Rows with missing values will be dropped.")
        df = df.dropna(subset=required_columns + [target_column])

    return df

def create_model():
    """Create and configure a Random Forest model with optimized hyperparameters"""
    return RandomForestClassifier(
        n_estimators=Config.RF_N_ESTIMATORS,
        max_depth=Config.RF_MAX_DEPTH,
        min_samples_split=Config.RF_MIN_SAMPLES_SPLIT,
        min_samples_leaf=Config.RF_MIN_SAMPLES_LEAF,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1  # Use all available cores
    )

def train_model(model_type, feature_columns):
    """
    Generic function to train a model

    Args:
        model_type: Type of model ('Product' or 'Account')
        feature_columns: List of feature column names

    Returns:
        dict: Training results including metrics
    """
    try:
        data_path = get_data_path(model_type)
        logger.info(f"Training {model_type} model from {data_path}")

        # Load and validate data
        data = pd.read_excel(data_path)
        data = validate_data(data, feature_columns)

        X = data[feature_columns]
        y = data['Status']

        # Check class distribution
        class_counts = y.value_counts()
        logger.info(f"Class distribution: {class_counts.to_dict()}")

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Create and train model
        model = create_model()
        model.fit(X_train, y_train)

        # Evaluate model
        y_pred = model.predict(X_test)
        y_train_pred = model.predict(X_train)

        # Calculate metrics
        train_accuracy = accuracy_score(y_train, y_train_pred)
        test_accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

        # Cross-validation score
        cv_scores = cross_val_score(model, X, y, cv=5, scoring='accuracy')

        # Feature importance
        feature_importance = dict(zip(feature_columns, model.feature_importances_))

        # Save model
        model_path = get_model_path(model_type)
        joblib.dump(model, model_path)
        logger.info(f"Model saved to {model_path}")

        # Clear cache to force reload of new model
        load_model_cached.cache_clear()
        model_cache.clear()

        results = {
            'status': 'success',
            'model_type': model_type,
            'timestamp': datetime.now().isoformat(),
            'metrics': {
                'train_accuracy': round(train_accuracy, 4),
                'test_accuracy': round(test_accuracy, 4),
                'precision': round(precision, 4),
                'recall': round(recall, 4),
                'f1_score': round(f1, 4),
                'cv_mean_accuracy': round(cv_scores.mean(), 4),
                'cv_std_accuracy': round(cv_scores.std(), 4)
            },
            'data_info': {
                'total_samples': len(data),
                'train_samples': len(X_train),
                'test_samples': len(X_test),
                'features': feature_columns,
                'class_distribution': class_counts.to_dict()
            },
            'feature_importance': {k: round(v, 4) for k, v in feature_importance.items()}
        }

        logger.info(f"Training completed successfully: {results}")
        return results

    except FileNotFoundError as e:
        logger.error(f"File not found: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Error training {model_type} model: {str(e)}", exc_info=True)
        raise

def predict(model_type, features, feature_names):
    """
    Generic function to make predictions

    Args:
        model_type: Type of model ('Product' or 'Account')
        features: Feature values as numpy array
        feature_names: Names of features for logging

    Returns:
        dict: Prediction results
    """
    try:
        # Load model from cache
        model = load_model_cached(model_type)

        # Make prediction
        prediction_proba = model.predict_proba(features)[0]
        prediction_class = model.predict(features)[0]

        # Get win probability (probability of positive class)
        win_probability = prediction_proba[1] if len(prediction_proba) > 1 else prediction_proba[0]

        results = {
            'model_type': model_type,
            'win_percentage': int(round(win_probability * 100)),
            'confidence': round(max(prediction_proba) * 100, 2),
            'predicted_class': int(prediction_class),
            'class_probabilities': {i: round(prob * 100, 2) for i, prob in enumerate(prediction_proba)}
        }

        logger.info(f"Prediction made: {results}")
        return results

    except FileNotFoundError as e:
        logger.error(str(e))
        raise
    except Exception as e:
        logger.error(f"Error making prediction: {str(e)}", exc_info=True)
        raise

# Routes
@app.route("/")
def index():
    return render_template('index.html')

@app.route("/product-prediction")
def product_prediction():
    return render_template('product-prediction.html')

@app.route("/account-prediction")
def account_prediction():
    return render_template('account-prediction.html')

@app.route("/train1", methods=['GET'])
def train_product():
    """Train the Product prediction model"""
    try:
        results = train_model('Product', ['Engineerid', 'Productid'])
        return jsonify(results), 200
    except FileNotFoundError as e:
        return jsonify({'error': str(e), 'status': 'failed'}), 404
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'failed'}), 500

@app.route("/train2", methods=['GET'])
def train_account():
    """Train the Account prediction model"""
    try:
        results = train_model('Account', ['Engineerid', 'Accountid'])
        return jsonify(results), 200
    except FileNotFoundError as e:
        return jsonify({'error': str(e), 'status': 'failed'}), 404
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'failed'}), 500

@app.route("/predict/Product", methods=['POST'])
def predict_product():
    """Predict win percentage for Product"""
    try:
        data = request.json
        required_fields = ['Engineerid', 'Productid']

        if not data:
            return jsonify({"error": "Request body is empty"}), 400

        if not all(field in data for field in required_fields):
            return jsonify({"error": f"Missing required fields: {required_fields}"}), 400

        # Validate input types
        try:
            features = np.array([
                float(data['Engineerid']),
                float(data['Productid'])
            ]).reshape(1, -1)
        except (ValueError, TypeError) as e:
            return jsonify({"error": f"Invalid input type: {str(e)}"}), 400

        results = predict('Product', features, required_fields)
        return jsonify(results), 200

    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/predict/Account", methods=['POST'])
def predict_account():
    """Predict win percentage for Account"""
    try:
        data = request.json
        required_fields = ['Engineerid', 'Accountid']

        if not data:
            return jsonify({"error": "Request body is empty"}), 400

        if not all(field in data for field in required_fields):
            return jsonify({"error": f"Missing required fields: {required_fields}"}), 400

        # Validate input types
        try:
            features = np.array([
                float(data['Engineerid']),
                float(data['Accountid'])
            ]).reshape(1, -1)
        except (ValueError, TypeError) as e:
            return jsonify({"error": f"Invalid input type: {str(e)}"}), 400

        results = predict('Account', features, required_fields)
        return jsonify(results), 200

    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/health", methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models': {
            'product': get_model_path('Product').is_file(),
            'account': get_model_path('Account').is_file()
        }
    }), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == "__main__":
    logger.info(f"Starting Flask application on {Config.HOST}:{Config.PORT}")
    logger.info(f"Debug mode: {Config.DEBUG}")
    logger.info(f"Excel directory: {Config.EXCEL_DIR}")
    logger.info(f"Model directory: {Config.MODEL_DIR}")
    app.run(debug=Config.DEBUG, host=Config.HOST, port=Config.PORT)
