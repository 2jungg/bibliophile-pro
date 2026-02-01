import re

def clean_korean_text(text):
    if not text or not isinstance(text, str):
        return ""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove special characters except basic punctuation
    text = re.sub(r'[^가-힣a-zA-Z0-9\s.,!?]', ' ', text)
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def tokenize_simple(text):
    # Simple whitespace tokenization as a fallback or for TF-IDF
    return text.split()
