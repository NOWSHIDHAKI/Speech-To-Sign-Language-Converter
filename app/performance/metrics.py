import time
import uuid
import numpy as np
from typing import Dict, List, Optional
from app.database.repository import Repository

class PerformanceMetrics:
    """Tracks and calculates performance metrics across the pipeline."""
    
    STAGE_NAMES = [
        'audio_capture', 'whisper', 'preprocessing', 'language_detection',
        'gloss_translation', 'gesture_retrieval', 'animation_startup'
    ]

    def __init__(self, repository: Optional[Repository] = None):
        self.repo = repository
        self._timers: Dict[str, dict] = {}
        self._recent_metrics: List[dict] = []
        self._current_session_metrics: Dict[str, float] = {}

    def start_timer(self, stage: str) -> str:
        """Start a timer for a pipeline stage."""
        timer_id = str(uuid.uuid4())
        self._timers[timer_id] = {
            'stage': stage,
            'start_time': time.time()
        }
        return timer_id

    def stop_timer(self, timer_id: str) -> float:
        """Stop a timer and record duration."""
        if timer_id not in self._timers:
            return 0.0
            
        timer = self._timers.pop(timer_id)
        duration_ms = (time.time() - timer['start_time']) * 1000
        
        self.record(timer['stage'], duration_ms)
        return duration_ms

    def record(self, stage: str, duration_ms: float) -> None:
        """Record a specific metric."""
        if stage not in self.STAGE_NAMES:
            return
            
        metric = {
            'stage': stage,
            'duration_ms': duration_ms,
            'timestamp': time.time()
        }
        
        self._current_session_metrics[stage] = duration_ms
        self._recent_metrics.append(metric)
        if len(self._recent_metrics) > 1000:
            self._recent_metrics.pop(0)
            
        if self.repo:
            try:
                self.repo.save_metric(stage, duration_ms)
            except Exception as e:
                print(f"Error saving metric to DB: {e}")

    def get_current_latency(self) -> dict:
        """Get latencies for the most recent pipeline run."""
        latency = {stage: self._current_session_metrics.get(stage, 0.0) for stage in self.STAGE_NAMES}
        latency['total'] = sum(latency.values())
        return latency

    def get_stats(self) -> dict:
        """Get statistical aggregates for all stages."""
        stats = {
            'average': 0.0,
            'p50': 0.0,
            'p95': 0.0,
            'per_stage_stats': {}
        }
        
        if not self._recent_metrics:
            return stats
            
        total_durations = [m['duration_ms'] for m in self._recent_metrics]
        stats['average'] = sum(total_durations) / len(total_durations)
        stats['p50'] = float(np.percentile(total_durations, 50))
        stats['p95'] = float(np.percentile(total_durations, 95))
        
        for stage in self.STAGE_NAMES:
            stage_durations = [m['duration_ms'] for m in self._recent_metrics if m['stage'] == stage]
            if stage_durations:
                stats['per_stage_stats'][stage] = {
                    'count': len(stage_durations),
                    'average': sum(stage_durations) / len(stage_durations),
                    'p50': float(np.percentile(stage_durations, 50)),
                    'p95': float(np.percentile(stage_durations, 95))
                }
                
        return stats

    def reset(self) -> None:
        """Clear in-memory metrics."""
        self._timers.clear()
        self._recent_metrics.clear()
        self._current_session_metrics.clear()
