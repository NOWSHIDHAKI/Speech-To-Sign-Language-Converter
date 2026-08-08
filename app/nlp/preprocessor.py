import re

class TextPreprocessor:
    """
    Preprocess and normalize text before ISL conversion.
    """
    def __init__(self):
        self.contractions = {
            "i'm": "i am",
            "don't": "do not",
            "can't": "cannot",
            "won't": "will not",
            "it's": "it is",
            "didn't": "did not"
        }
        self.filler_words = {'um', 'uh', 'like', 'you know'}

    def preprocess(self, text: str, language: str = 'en') -> dict:
        original = text
        text = text.lower()
        
        # Expand contractions
        for k, v in self.contractions.items():
            text = text.replace(k, v)
            
        # Remove filler words
        for f in self.filler_words:
            text = re.sub(rf'\b{f}\b', '', text)
            
        # Remove punctuation except question marks?
        text = re.sub(r'[^\w\s\?]', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        
        tokens = text.split()
        
        return {
            "original": original,
            "normalized": text,
            "tokens": tokens,
            "language": language
        }
