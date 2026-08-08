import json
import os
from typing import List, Dict, Optional
from app.config import settings

class Fingerspeller:
    """Manages fingerspelling animations."""
    
    def __init__(self):
        self._data: Dict[str, dict] = {}
        self.file_path = os.path.join(settings.data_dir, "fingerspelling.json")
        self._load()
        
    def _load(self) -> None:
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self._data = json.load(f)
        except Exception as e:
            print(f"Error loading fingerspelling dictionary: {e}")
            
    def spell(self, word: str) -> List[dict]:
        """Convert a word into a list of letter animations."""
        result = []
        for char in word.upper():
            if char.isalnum():
                letter_info = self.get_letter(char)
                if letter_info:
                    result.append(letter_info)
        return result
        
    def get_letter(self, letter: str) -> Optional[dict]:
        """Get animation info for a single letter or digit."""
        char = letter.upper()
        if char in self._data:
            entry = self._data[char]
            anim_file = entry.get('animation')
            return {
                'letter': char,
                'animation': anim_file,
                'description': entry.get('description', ''),
                'duration': entry.get('duration', 1.0),
                'available': bool(anim_file)
            }
        return None
        
    def get_all(self) -> Dict[str, dict]:
        """Get all fingerspelling entries."""
        return dict(self._data)
