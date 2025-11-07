



# Sales Prediction App

A **Flask-based web application** for predicting sales opportunities for **Products** and **Accounts** using machine learning. This app uses **Random Forest Classifiers** with optimized hyperparameters to estimate the win probability for given engineers, products, and accounts.

## Features

* Train machine learning models for **Product** and **Account** predictions
* Predict **win percentage** for new input data with confidence scores
* **Comprehensive model evaluation** with accuracy, precision, recall, F1-score, and cross-validation
* **Model caching** for improved prediction performance
* **Data validation** and preprocessing
* **Logging system** for debugging and monitoring
* **Environment-based configuration** for different deployment scenarios
* Simple, responsive front-end using HTML templates
* RESTful API endpoints for integration with other systems
* Supports **Excel** input files for training

## What's New (Improvements)

### Code Quality
* Eliminated code duplication with generic `train_model()` and `predict()` functions (DRY principle)
* Added comprehensive documentation and type hints
* Implemented proper error handling with consistent JSON responses
* Added logging to file and console

### Performance
* Model caching with LRU cache to avoid reloading models on every prediction
* Optimized Random Forest hyperparameters (n_estimators, max_depth, etc.)
* Parallel processing with n_jobs=-1

### Reliability
* Fixed hardcoded paths - now uses relative paths that work across environments
* Data validation to check for missing values and required columns
* Input type validation for API requests
* Proper HTTP status codes for all responses

### Monitoring & Debugging
* Comprehensive logging system (app.log file + console output)
* Model evaluation metrics (accuracy, precision, recall, F1-score)
* Cross-validation scores to assess model stability
* Feature importance analysis
* Health check endpoint
* Detailed training results with data statistics

### Configuration
* Environment-based configuration using .env files
* Separate model directory for better organization
* Configurable hyperparameters
* Debug mode controlled via environment variables

## Project Structure

```
Sales-Prediction/
│
├── test.py                   # Main Flask application
├── requirements.txt          # Python dependencies (cleaned up)
├── .env.example             # Example environment configuration
├── .gitignore               # Git ignore rules
├── app.log                  # Application logs (auto-generated)
│
├── templates/               # HTML templates
│   ├── index.html
│   ├── product-prediction.html
│   └── account-prediction.html
│
├── excel/                   # Input Excel files for training
│   ├── Product.xlsx
│   └── Account.xlsx
│
└── models/                  # Saved models (auto-created)
    ├── model_product.pkl
    └── model_account.pkl
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Amosprakash/Sales-Prediction.git
cd Sales-Prediction
```

2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the environment:

* **Windows**: `venv\Scripts\activate`
* **Linux/Mac**: `source venv/bin/activate`

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. (Optional) Configure environment variables:

```bash
cp .env.example .env
# Edit .env file to customize settings
```

## Usage

1. **Start the Flask app:**

```bash
python test.py
```

2. Open your browser and go to:

```
http://localhost:3000/
```

3. Navigate to:

   * **Home**: `/`
   * **Product Prediction**: `/product-prediction`
   * **Account Prediction**: `/account-prediction`

## API Endpoints

### Health Check

Check if the application is running and which models are available:

```
GET /health

Response:
{
  "status": "healthy",
  "timestamp": "2025-01-15T10:30:00",
  "models": {
    "product": true,
    "account": true
  }
}
```

### Train Models

Train models and get detailed evaluation metrics:

* **Train Product Model**:

```
GET /train1

Response:
{
  "status": "success",
  "model_type": "Product",
  "timestamp": "2025-01-15T10:30:00",
  "metrics": {
    "train_accuracy": 0.9234,
    "test_accuracy": 0.8876,
    "precision": 0.8912,
    "recall": 0.8876,
    "f1_score": 0.8854,
    "cv_mean_accuracy": 0.8923,
    "cv_std_accuracy": 0.0234
  },
  "data_info": {
    "total_samples": 1000,
    "train_samples": 800,
    "test_samples": 200,
    "features": ["Engineerid", "Productid"],
    "class_distribution": {"0": 450, "1": 550}
  },
  "feature_importance": {
    "Engineerid": 0.5234,
    "Productid": 0.4766
  }
}
```

* **Train Account Model**:

```
GET /train2
```
(Same response format as above)

### Make Predictions

Get win percentage predictions with confidence scores:

* **Product Prediction**:

```
POST /predict/Product
Content-Type: application/json

Body:
{
  "Engineerid": 123,
  "Productid": 456
}

Response:
{
  "model_type": "Product",
  "win_percentage": 78,
  "confidence": 78.5,
  "predicted_class": 1,
  "class_probabilities": {
    "0": 22.5,
    "1": 78.5
  }
}
```

* **Account Prediction**:

```
POST /predict/Account
Content-Type: application/json

Body:
{
  "Engineerid": 123,
  "Accountid": 789
}

Response:
{
  "model_type": "Account",
  "win_percentage": 85,
  "confidence": 85.2,
  "predicted_class": 1,
  "class_probabilities": {
    "0": 14.8,
    "1": 85.2
  }
}
```

## Configuration

Create a `.env` file (copy from `.env.example`) to customize:

```env
FLASK_DEBUG=False          # Set to True for development
FLASK_HOST=0.0.0.0        # Host to bind to
FLASK_PORT=3000           # Port to run on
```

Model hyperparameters can be adjusted in the `Config` class in `test.py`:
* `RF_N_ESTIMATORS`: Number of trees (default: 100)
* `RF_MAX_DEPTH`: Maximum tree depth (default: 10)
* `RF_MIN_SAMPLES_SPLIT`: Minimum samples to split (default: 5)
* `RF_MIN_SAMPLES_LEAF`: Minimum samples per leaf (default: 2)

## Error Handling

The API returns appropriate HTTP status codes:

* `200`: Success
* `400`: Bad request (missing fields, invalid input)
* `404`: Resource not found (model not trained, endpoint doesn't exist)
* `500`: Internal server error

## Logging

All application activity is logged to:
* `app.log` file in the project directory
* Console output (stdout)

Log entries include:
* Training progress and results
* Prediction requests
* Errors and exceptions with stack traces
* Model loading/caching activity

## Data Requirements

Excel files should have the following structure:

**Product.xlsx:**
| Engineerid | Productid | Status |
|------------|-----------|--------|
| 123        | 456       | 1      |
| 124        | 457       | 0      |

**Account.xlsx:**
| Engineerid | Accountid | Status |
|------------|-----------|--------|
| 123        | 789       | 1      |
| 124        | 790       | 0      |

* `Status`: Binary classification (0 = loss, 1 = win)

## Best Practices

1. Always train models before making predictions
2. Check the `/health` endpoint to verify model availability
3. Monitor `app.log` for debugging issues
4. Use environment variables for production deployments
5. Review model evaluation metrics after training to ensure quality
6. Retrain models periodically with new data

## Troubleshooting

**Model not found error:**
* Train the model first using `/train1` or `/train2` endpoint

**File not found error:**
* Ensure Excel files are in the `excel/` directory
* Check file names match exactly: `Product.xlsx` and `Account.xlsx`

**Poor model performance:**
* Check class distribution in training results
* Ensure sufficient training data
* Review feature importance scores
* Adjust hyperparameters in Config class

## License

This project is licensed under the MIT License.


