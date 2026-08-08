class CodeMixDetector:
    """
    Detects and normalizes code-mixed text.
    """
    def __init__(self):
        self.hindi_en_map = {
            'mujhe': 'I',
            'jaana': 'go',
            'hai': 'is',
            'kal': 'tomorrow',
            'aaj': 'today'
        }

    def detect(self, text: str) -> dict:
        words = text.lower().split()
        mixed = False
        segments = []
        for w in words:
            if w in self.hindi_en_map:
                mixed = True
                segments.append({"text": w, "language": "hi"})
            else:
                segments.append({"text": w, "language": "en"})
                
        return {
            "is_mixed": mixed,
            "languages": ["hi", "en"] if mixed else ["en"],
            "segments": segments,
            "primary_language": "en"
        }
        
    def normalize(self, text: str, target_language: str = 'en') -> str:
        if target_language != 'en':
            return text
            
        words = text.lower().split()
        normalized = []
        for w in words:
            normalized.append(self.hindi_en_map.get(w, w))
            
        return ' '.join(normalized)
