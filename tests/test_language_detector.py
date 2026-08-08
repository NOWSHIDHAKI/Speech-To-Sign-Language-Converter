import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.language.detector import LanguageDetector

def test_english_detection():
    detector = LanguageDetector()
    assert detector.detect("Hello world")["language"] == "en"

def test_hindi_detection():
    detector = LanguageDetector()
    assert detector.detect("mujhe jaana hai", whisper_language="hi")["language"] == "hi"

def test_mixed_language():
    detector = LanguageDetector()
    res = detector.detect("Hello नमस्ते")
    assert res["language"] in ["en", "hi", "unknown"]

def test_empty_string():
    detector = LanguageDetector()
    assert detector.detect("")["language"] == "en"
