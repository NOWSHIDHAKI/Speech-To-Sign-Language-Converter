import os
from typing import Dict, List, Optional
from app.dictionary.gesture_dictionary import GestureDictionary
from app.animation.fingerspelling import Fingerspeller
from app.config import settings

class AnimationManager:
    """Manages animation files and retrieval."""
    
    def __init__(self, dictionary: GestureDictionary):
        self.dictionary = dictionary
        self.fingerspeller = Fingerspeller()
        self._cache: Dict[str, dict] = {}
        self.animations_dir = os.path.join(settings.assets_dir, 'animations')

    def get_animation(self, gloss: str) -> dict:
        """Get animation info for a gloss."""
        if gloss in self._cache:
            return self._cache[gloss]
            
        entry = self.dictionary.lookup(gloss)
        if entry:
            anim_file = entry.get('animation')
            available = self.is_animation_available(anim_file) if anim_file else False
            result = {
                'gloss': gloss,
                'animation_file': anim_file,
                'animation_available': available,
                'duration': entry.get('duration', 1.0),
                'description': entry.get('description', ''),
                'validation_status': entry.get('validation_status', 'unverified'),
                'type': 'sign'
            }
        else:
            result = {
                'gloss': gloss,
                'animation_file': None,
                'animation_available': False,
                'duration': 0.0,
                'description': '',
                'validation_status': 'missing',
                'type': 'sign'
            }
            
        self._cache[gloss] = result
        return result

    def get_fingerspelling(self, word: str) -> List[dict]:
        """Get list of letter animations for a word."""
        return self.fingerspeller.spell(word)

    def is_animation_available(self, filename: str) -> bool:
        """Check if GLB file actually exists on disk."""
        if not filename:
            return False
        path = os.path.join(self.animations_dir, filename)
        return os.path.exists(path)
