import json
import threading
import os
from typing import Optional, Dict, List

from app.config import settings

class GestureDictionary:
    """
    Manages the dictionary of ISL gestures, loaded from JSON.
    Implemented as a thread-safe singleton.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(GestureDictionary, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self._dict_lock = threading.Lock()
        self._data: Dict[str, dict] = {}
        self.file_path = os.path.join(settings.data_dir, "gesture_dictionary.json")
        self.reload()
        self._initialized = True

    def reload(self) -> None:
        """Reload the dictionary from the JSON file."""
        with self._dict_lock:
            try:
                if os.path.exists(self.file_path):
                    with open(self.file_path, 'r', encoding='utf-8') as f:
                        self._data = json.load(f)
                else:
                    self._data = {}
            except Exception as e:
                print(f"Error loading gesture dictionary: {e}")
                self._data = {}

    def lookup(self, gloss: str) -> Optional[dict]:
        """Look up a gesture by gloss (case-insensitive)."""
        with self._dict_lock:
            for k, v in self._data.items():
                if k.lower() == gloss.lower():
                    return v
            return None

    def search(self, query: str, category: Optional[str] = None, language: Optional[str] = None) -> List[dict]:
        """Search gestures by partial match, filter by category/language."""
        results = []
        query = query.lower()
        with self._dict_lock:
            for k, v in self._data.items():
                if query in k.lower() or query in v.get('description', '').lower():
                    if category and v.get('category', '').lower() != category.lower():
                        continue
                    if language and v.get('language', '').lower() != language.lower():
                        continue
                    results.append(v)
        return results

    def get_all(self) -> Dict[str, dict]:
        """Get all gesture entries."""
        with self._dict_lock:
            return dict(self._data)

    def get_categories(self) -> List[str]:
        """Get list of unique categories."""
        categories = set()
        with self._dict_lock:
            for v in self._data.values():
                if 'category' in v and v['category']:
                    categories.add(v['category'])
        return sorted(list(categories))

    def add(self, gloss: str, data: dict) -> bool:
        """Add a new entry and save to JSON."""
        with self._dict_lock:
            self._data[gloss] = data
        self.save()
        return True

    def update(self, gloss: str, data: dict) -> bool:
        """Update an existing entry."""
        with self._dict_lock:
            if gloss in self._data:
                self._data[gloss].update(data)
                self.save()
                return True
            return False

    def delete(self, gloss: str) -> bool:
        """Remove an entry."""
        with self._dict_lock:
            if gloss in self._data:
                del self._data[gloss]
                self.save()
                return True
            return False

    def save(self) -> None:
        """Persist dictionary to JSON file."""
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self._data, f, indent=4)
        except Exception as e:
            print(f"Error saving gesture dictionary: {e}")

    def get_stats(self) -> dict:
        """Get counts by validation status."""
        stats = {}
        with self._dict_lock:
            for v in self._data.values():
                status = v.get('validation_status', 'unknown')
                stats[status] = stats.get(status, 0) + 1
        return stats
