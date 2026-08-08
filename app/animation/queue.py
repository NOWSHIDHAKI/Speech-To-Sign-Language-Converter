from typing import List, Dict, Optional, Callable
from app.animation.manager import AnimationManager

class AnimationQueue:
    """Manages the playback queue of animations."""
    
    def __init__(self):
        self._queue: List[dict] = []
        self._current_index = -1
        self._is_playing = False
        self._is_paused = False
        self._speed = 1.0
        self._on_animation_complete_cb = None
        self._on_queue_complete_cb = None
        
    def set_glosses(self, glosses: List[str], animation_manager: AnimationManager) -> None:
        """Populate the queue with animations for glosses."""
        self._queue = []
        for g in glosses:
            anim_info = animation_manager.get_animation(g)
            if anim_info['animation_available']:
                self._queue.append({
                    'gloss': g,
                    'animation_info': anim_info,
                    'status': 'pending'
                })
        self._current_index = -1
        self.stop()
        
    def play(self) -> None:
        """Start or resume playback."""
        if not self._queue:
            return
        self._is_playing = True
        self._is_paused = False
        if self._current_index == -1:
            self._current_index = 0
            if self._current_index < len(self._queue):
                self._queue[self._current_index]['status'] = 'current'
                
    def pause(self) -> None:
        """Pause playback."""
        self._is_paused = True
        
    def resume(self) -> None:
        """Resume playback."""
        if self._is_playing and self._is_paused:
            self._is_paused = False
            
    def stop(self) -> None:
        """Stop and reset queue."""
        self._is_playing = False
        self._is_paused = False
        self._current_index = -1
        for item in self._queue:
            item['status'] = 'pending'
            
    def next(self) -> Optional[dict]:
        """Advance to next animation."""
        if not self._queue:
            return None
            
        if self._current_index >= 0 and self._current_index < len(self._queue):
            self._queue[self._current_index]['status'] = 'completed'
            if self._on_animation_complete_cb:
                self._on_animation_complete_cb()
                
        self._current_index += 1
        if self._current_index < len(self._queue):
            self._queue[self._current_index]['status'] = 'current'
            return self._queue[self._current_index]
        else:
            self._is_playing = False
            if self._on_queue_complete_cb:
                self._on_queue_complete_cb()
            return None
            
    def previous(self) -> Optional[dict]:
        """Go to previous animation."""
        if not self._queue or self._current_index <= 0:
            return None
            
        if self._current_index < len(self._queue):
            self._queue[self._current_index]['status'] = 'pending'
            
        self._current_index -= 1
        self._queue[self._current_index]['status'] = 'current'
        return self._queue[self._current_index]
        
    def replay(self) -> None:
        """Replay current animation."""
        if self._current_index >= 0 and self._current_index < len(self._queue):
            self._queue[self._current_index]['status'] = 'current'
            
    @property
    def current(self) -> Optional[str]:
        if 0 <= self._current_index < len(self._queue):
            return self._queue[self._current_index]['gloss']
        return None
        
    @property
    def current_index(self) -> int:
        return self._current_index
        
    @property
    def queue(self) -> List[dict]:
        return self._queue
        
    @property
    def is_playing(self) -> bool:
        return self._is_playing and not self._is_paused
        
    @property
    def is_paused(self) -> bool:
        return self._is_paused
        
    @property
    def progress(self) -> float:
        if not self._queue:
            return 0.0
        if self._current_index < 0:
            return 0.0
        return min(1.0, (self._current_index + 1) / len(self._queue))
        
    def set_speed(self, speed: float) -> None:
        """Set playback speed (0.5 to 2.0)."""
        self._speed = max(0.5, min(2.0, float(speed)))
        
    def get_display_queue(self) -> List[dict]:
        """Return the current display state of the queue."""
        return list(self._queue)
        
    def on_animation_complete(self, callback: Callable) -> None:
        self._on_animation_complete_cb = callback
        
    def on_queue_complete(self, callback: Callable) -> None:
        self._on_queue_complete_cb = callback
