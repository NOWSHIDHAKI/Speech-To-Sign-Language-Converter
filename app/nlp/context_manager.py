import time
from threading import Lock

class ConversationContext:
    """
    Manages sliding window of recent conversational context.
    """
    def __init__(self, max_length: int = 10, enabled: bool = True):
        self.max_length = max_length
        self._enabled = enabled
        self._context = []
        self._lock = Lock()
        
    @property
    def is_enabled(self) -> bool:
        return self._enabled

    def add(self, text: str, gloss: list, timestamp: float = None):
        if not self._enabled:
            return
            
        if timestamp is None:
            timestamp = time.time()
            
        with self._lock:
            self._context.append({
                "text": text,
                "gloss": gloss,
                "timestamp": timestamp
            })
            if len(self._context) > self.max_length:
                self._context.pop(0)

    def get_context(self, max_items: int = None) -> list:
        with self._lock:
            if max_items:
                return list(self._context[-max_items:])
            return list(self._context)
            
    def get_context_text(self) -> str:
        with self._lock:
            return " ".join([c["text"] for c in self._context])

    def clear(self):
        with self._lock:
            self._context = []
