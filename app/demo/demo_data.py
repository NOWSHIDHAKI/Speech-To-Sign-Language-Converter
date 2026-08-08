import json
import os
import time
from typing import List, Dict, Optional, Any
from app.config import settings

class DemoManager:
    """Manages demo sentences and processing."""
    
    def __init__(self):
        self._data: List[dict] = []
        self.file_path = os.path.join(settings.data_dir, "demo_sentences.json")
        self._load()
        
    def _load(self) -> None:
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self._data = json.load(f)
        except Exception as e:
            print(f"Error loading demo sentences: {e}")
            self._data = []
            
    def get_sentences(self) -> List[dict]:
        """Get all demo sentences."""
        return self._data
        
    def get_sentence(self, index: int) -> dict:
        """Get a specific demo sentence by index."""
        if 0 <= index < len(self._data):
            return self._data[index]
        return {}
        
    def get_by_category(self, category: str) -> List[dict]:
        """Get demo sentences filtered by category."""
        return [s for s in self._data if s.get('category', '').lower() == category.lower()]
        
    def process_demo(self, text: str, pipeline: Any) -> dict:
        """
        Run demo text through the real pipeline.
        Expected pipeline interface:
        - preprocessor: has .normalize(text) -> str, .detect_language(text) -> str
        - gloss_converter: has .translate(text, language) -> List[str]
        - animation_manager: has .get_animation(gloss) -> dict
        """
        start_time = time.time()
        
        # We assume pipeline has these attributes
        preprocessor = getattr(pipeline, 'preprocessor', None)
        gloss_converter = getattr(pipeline, 'gloss_converter', None)
        animation_manager = getattr(pipeline, 'animation_manager', None)
        
        if not (preprocessor and gloss_converter and animation_manager):
            return {"error": "Invalid pipeline object passed to demo manager"}
            
        language = preprocessor.detect_language(text)
        normalized = preprocessor.normalize(text)
        glosses = gloss_converter.translate(normalized, language)
        
        animations = []
        for g in glosses:
            anim = animation_manager.get_animation(g)
            animations.append(anim)
            
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            'text': text,
            'language': language,
            'normalized': normalized,
            'gloss': glosses,
            'animations': animations,
            'confidence': 1.0,  # Demo is always 100% confident in input
            'latency': latency_ms
        }
