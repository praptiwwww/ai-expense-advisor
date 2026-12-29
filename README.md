# AI-Powered Expense Categorization & Budget Advisor

A full-stack Streamlit web application that automatically categorizes bank transactions using Machine Learning (`TF-IDF` + `Logistic Regression` with keyword fallback), tracks category budgets, supports multiple currencies, and protects access with SQLite + `bcrypt` authentication.

## Features

- **Authentication**: Sign up and log in with hashed passwords stored in a local SQLite database (`users.db`, auto-created on first run).
- **CSV Upload & Sample Data**: Upload bank transactions (`Date`, `Description`, `Amount`) or explore with the bundled 100-row `sample_data.csv`.
- **ML Expense Categorization**: Preprocesses transaction descriptions and classifies them into **Food**, **Travel**, **Shopping**, **Bills**, and **Others** using scikit-learn, with a keyword fallback for unseen terms.
- **Manual Override**: Edit predicted categories inline via an interactive table and watch charts and insights update instantly.
- **Multi-Currency Support**: Switch between `$ (Dollar)`, `£ (Pound)`, `₹ (Rupee)`, and `₽ (Ruble)`.
- **Interactive Visualizations**: Category-wise expense donut chart and monthly spending trend bar chart powered by Plotly.
- **Budget Alerts & Insights**: Configure per-category budgets in the sidebar to receive overspending warnings and reduction recommendations.

## Project Structure

- `app.py` — Streamlit frontend (auth gate, dashboard, charts, editor, insights)
- `model.py` — `ExpenseModel` pipeline (`TfidfVectorizer` + `LogisticRegression` + keyword fallback)
- `utils.py` — Text preprocessing helper
- `database.py` — SQLite + `bcrypt` user storage and verification
- `generate_data.py` — Generates `sample_data.csv` (100 rows)
- `sample_data.csv` — Sample transaction dataset
- `requirements.txt` — Python dependencies

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
