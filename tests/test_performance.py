import sys, os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.performance.metrics import PerformanceMetrics

def test_start_and_stop_timer():
    pm = PerformanceMetrics()
    timer_id = pm.start_timer("audio_capture")
    time.sleep(0.01)
    dur = pm.stop_timer(timer_id)
    assert dur > 0
    assert "audio_capture" in pm._current_session_metrics

def test_record():
    pm = PerformanceMetrics()
    pm.record("whisper", 0.05)
    assert pm._current_session_metrics["whisper"] == 0.05
    assert len(pm._recent_metrics) == 1

def test_get_current_latency():
    pm = PerformanceMetrics()
    pm.record("whisper", 0.1)
    pm.record("preprocessing", 0.05)
    latency = pm.get_current_latency()
    assert latency["whisper"] == 0.1
    assert latency["preprocessing"] == 0.05
    import pytest
    assert latency["total"] == pytest.approx(0.15)

def test_get_stats():
    pm = PerformanceMetrics()
    pm.record("whisper", 0.1)
    pm.record("whisper", 0.2)
    stats = pm.get_stats()
    assert "whisper" in stats["per_stage_stats"]
    assert stats["per_stage_stats"]["whisper"]["count"] == 2
    import pytest
    assert stats["per_stage_stats"]["whisper"]["average"] == pytest.approx(0.15)

def test_reset():
    pm = PerformanceMetrics()
    pm.record("whisper", 0.1)
    pm.reset()
    assert len(pm._recent_metrics) == 0
    assert len(pm._current_session_metrics) == 0
