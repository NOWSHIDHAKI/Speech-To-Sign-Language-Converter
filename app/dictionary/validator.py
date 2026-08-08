from typing import List, Dict
from .gesture_dictionary import GestureDictionary

class GestureValidator:
    """Validates gestures against the dictionary."""
    
    def validate(self, gloss: str, dictionary: GestureDictionary) -> dict:
        """Validate a single gloss."""
        entry = dictionary.lookup(gloss)
        if entry:
            return {
                'gloss': gloss,
                'status': entry.get('validation_status', 'unverified'),
                'animation_available': bool(entry.get('animation')),
                'has_description': bool(entry.get('description')),
                'confidence': 1.0 if entry.get('validation_status') == 'verified' else 0.5
            }
        return {
            'gloss': gloss,
            'status': 'missing',
            'animation_available': False,
            'has_description': False,
            'confidence': 0.0
        }

    def validate_batch(self, glosses: List[str], dictionary: GestureDictionary) -> List[dict]:
        """Validate a list of glosses."""
        return [self.validate(g, dictionary) for g in glosses]

    def get_validation_summary(self, dictionary: GestureDictionary) -> dict:
        """Get overall statistics from the dictionary."""
        return dictionary.get_stats()
