import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from utils import preprocess_text
import os

class ExpenseModel:
    def __init__(self):
        # Setting up our ML pipeline
        # TF-IDF handles tokenization (indirectly via our preprocessor) and extracts features
        # Logistic Regression learns to classify those features into categories
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('clf', LogisticRegression(random_state=42))
        ])
        self.is_trained = False
        
    def train(self, df):
        """
        Train the model using the provided DataFrame.
        Expected columns: Description, Category.
        """
        try:
            # Ensure required columns are present
            if 'Description' not in df.columns or 'Category' not in df.columns:
                print("Missing required columns in training data.")
                return False
                
            # Preprocess the text descriptions for better model accuracy
            df['Clean_Description'] = df['Description'].apply(preprocess_text)
            
            # Train the ML pipeline
            self.model.fit(df['Clean_Description'], df['Category'])
            self.is_trained = True
            return True
        except Exception as e:
            print(f"Error training model: {e}")
            return False
            
    def predict(self, descriptions):
        """
        Predict categories for a list of descriptions.
        Handles unknown words with keyword fallback.
        """
        if not self.is_trained:
            # If not trained, attempt to load sample data and train
            data_path = os.path.join(os.path.dirname(__file__), 'sample_data.csv')
            if os.path.exists(data_path):
                sample_df = pd.read_csv(data_path)
                self.train(sample_df)
            else:
                return ["Unknown"] * len(descriptions)
            
        # Preprocess before predicting
        clean_desc = [preprocess_text(desc) for desc in descriptions]
        
        # Keyword dictionaries for fallback
        keyword_map = {
            'Food': ['zomato', 'swiggy', 'pizza', 'burger', 'cafe', 'restaurant', 'food', 'kfc', 'mcdonalds', 'swiggy', 'grocery', 'supermarket'],
            'Travel': ['uber', 'ola', 'lyft', 'train', 'bus', 'flight', 'airline', 'fuel', 'petrol', 'gas', 'metro'],
            'Shopping': ['amazon', 'flipkart', 'myntra', 'zara', 'shopping', 'store', 'mall', 'mart'],
            'Bills': ['electricity', 'water', 'internet', 'wifi', 'recharge', 'subscription', 'netflix', 'prime', 'bill']
        }
        
        # Extract TF-IDF features to check for completely unknown words
        tfidf_features = self.model.named_steps['tfidf'].transform(clean_desc)
        ml_predictions = self.model.named_steps['clf'].predict(tfidf_features)
        
        import numpy as np
        zero_rows = np.asarray(tfidf_features.sum(axis=1) == 0).flatten()
        
        results = []
        for i, desc in enumerate(clean_desc):
            if zero_rows[i]:
                # Apply keyword fallback if the ML model has no clue
                fallback_category = "Others"
                for cat, keywords in keyword_map.items():
                    if any(kw in desc for kw in keywords):
                        fallback_category = cat
                        break
                results.append(fallback_category)
            else:
                results.append(ml_predictions[i])
                
        return results
