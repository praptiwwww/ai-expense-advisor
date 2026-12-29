import re

def preprocess_text(text):
    """
    Preprocess transaction description:
    - lowercase
    - remove symbols
    - basic tokenization (split by space)
    """
    if not isinstance(text, str):
        return ""
    # Lowercase
    text = text.lower()
    # Remove symbols and numbers (keep only letters and spaces)
    text = re.sub(r'[^a-z\s]', '', text)
    # Tokenize and join (to remove extra spaces)
    tokens = text.split()
    return " ".join(tokens)
