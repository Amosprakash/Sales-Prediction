from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from pathlib import Path

app = Flask(__name__)
CORS(app)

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
    try:
        data = pd.read_excel("D:/python/Sales/excel/Product.xlsx")
        X = data[['Engineerid', 'Productid']]
        y = data['Status']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model_product = RandomForestClassifier(class_weight='balanced', random_state=42)
        model_product.fit(X_train, y_train)
        joblib.dump(model_product, 'model_product.pkl')
        return "Success: Product model is trained"
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/predict/Product", methods=['POST'])
def predict_product():
    try:
        data = request.json
        required_fields = ['Engineerid', 'Productid']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400
        features = np.array([data['Engineerid'], data['Productid']]).reshape(1, -1)
        model_file = Path("model_product.pkl")
        if model_file.is_file():
            model_product = joblib.load("model_product.pkl")
            prediction_proba = model_product.predict_proba(features)[0][1]
            return jsonify({'win Percentage': int(round(prediction_proba * 100))})
        else:
            return "Model file doesn't exist. Please train the model.", 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/train2", methods=['GET'])
def train_account():
    try:
        data = pd.read_excel("D:/python/Sales/excel/Account.xlsx")
        X = data[['Engineerid', 'Accountid']]
        y = data['Status']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model_account = RandomForestClassifier(class_weight='balanced', random_state=42)
        model_account.fit(X_train, y_train)
        joblib.dump(model_account, 'model_account.pkl')
        return "Success: Account model is trained"
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/predict/Account", methods=['POST'])
def predict_account():
    try:
        data = request.json
        required_fields = ['Engineerid', 'Accountid']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400
        features = np.array([data['Engineerid'], data['Accountid']]).reshape(1, -1)
        model_file = Path("model_account.pkl")
        if model_file.is_file():
            model_account = joblib.load("model_account.pkl")
            prediction_proba = model_account.predict_proba(features)[0][1]
            return jsonify({'win Percentage': int(round(prediction_proba * 100))})
        else:
            return "Model file doesn't exist. Please train the model.", 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=3000)
