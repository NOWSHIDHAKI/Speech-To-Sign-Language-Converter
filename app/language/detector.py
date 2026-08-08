class LanguageDetector:
    """
    Offline Language Detector based on heuristics.
    """
    def __init__(self):
        self.hindi_words = {'mujhe', 'hai', 'ka', 'ke', 'ko', 'jaana', 'kya', 'kyun'}
        
    def detect(self, text: str, whisper_language: str = None) -> dict:
        text_lower = text.lower()
        words = set(text_lower.split())
        
        # Simple heuristics
        hindi_overlap = len(words.intersection(self.hindi_words))
        
        is_code_mixed = False
        detected_lang = 'en'
        confidence = 0.5
        
        if whisper_language:
            detected_lang = whisper_language
            confidence = 0.8
            
        if hindi_overlap > 0:
            if detected_lang == 'en':
                is_code_mixed = True
                detected_lang = 'Hinglish'
            else:
                detected_lang = 'hi'
                
        return {
            "language": detected_lang,
            "confidence": confidence,
            "is_code_mixed": is_code_mixed,
            "details": {"hindi_words_found": hindi_overlap}
        }
