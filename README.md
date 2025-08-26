



# Sales Prediction App

A **Flask-based web application** for predicting sales opportunities for **Products** and **Accounts** using machine learning. This app uses **Random Forest Classifiers** to estimate the win probability for given engineers, products, and accounts.

---

## Features

* Train machine learning models for **Product** and **Account** predictions.
* Predict **win percentage** for new input data.
* Simple, responsive front-end using HTML templates.
* API endpoints available for integration with other systems.
* Supports **Excel** input files for training.

---

## Project Structure

```
Sales-Prediction/
│
├── test.py                  # Main Flask app
├── requirements.txt         # Python dependencies
├── templates/               # HTML templates
│   ├── index.html
│   ├── product-prediction.html
│   └── account-prediction.html
├── model_product.pkl         # Saved product model (optional)
├── model_account.pkl         # Saved account model (optional)
└── excel/                   # Input Excel files for training
    ├── Product.xlsx
    └── Account.xlsx
```

---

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

---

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

   * **Product Prediction**: `/product-prediction`
   * **Account Prediction**: `/account-prediction`

---

## API Endpoints

### Train Models

* **Train Product Model**:

```
GET /train1
```

* **Train Account Model**:

```
GET /train2
```

### Predict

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
  "win Percentage": 78
}
```

* **Account Prediction**:

```
POST /predict/Account
Content-Type: application/json
Body:
{
  "Engineerid": 123,
  "Accountid": 456
}
Response:
{
  "win Percentage": 85
}
```

---

## Notes

* Make sure Excel files are placed inside the `excel/` folder.
* Models (`.pkl`) are saved after training and loaded for prediction.
* Avoid committing `.venv/` or large `.pkl` files to GitHub to reduce repo size.

---

## License

This project is licensed under the MIT License.


