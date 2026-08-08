import sys, os
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.speech.whisper_engine import WhisperEngine

def test_is_loaded_initially():
    engine = WhisperEngine()
    assert not engine.is_loaded

def test_model_name_initially():
    engine = WhisperEngine()
    assert engine.model_name is None

def test_transcribe_error_when_not_loaded():
    engine = WhisperEngine()
    result = engine.transcribe("dummy.wav")
    assert "error" in result
