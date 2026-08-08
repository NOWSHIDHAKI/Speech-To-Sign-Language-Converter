import time
import logging
import numpy as np

logger = logging.getLogger(__name__)

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False


class WhisperEngine:
    def __init__(self):
        self.model = None
        self._is_loaded = False
        self._model_name = None
        self._device = None

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    @property
    def model_name(self) -> str:
        return self._model_name

    def load_model(self, model_name: str = 'base', device: str = 'cpu', compute_type: str = 'int8'):
        if not FASTER_WHISPER_AVAILABLE:
            logger.error("faster-whisper is not installed.")
            return False

        if self._is_loaded and self._model_name == model_name and self._device == device:
            return True

        logger.info(f"Loading Whisper model '{model_name}' on {device} ({compute_type})...")
        start_time = time.time()
        try:
            self.model = WhisperModel(model_size_or_path=model_name, device=device, compute_type=compute_type)
            self._is_loaded = True
            self._model_name = model_name
            self._device = device
            logger.info(f"Model loaded in {time.time() - start_time:.2f}s")
            return True
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            self._is_loaded = False
            self.model = None
            return False

    def unload_model(self):
        self.model = None
        self._is_loaded = False
        self._model_name = None
        # Suggest garbage collection if needed
        
    def transcribe(self, audio: np.ndarray) -> dict:
        if not self._is_loaded or self.model is None:
            return {"error": "Model not loaded or faster-whisper not available."}
        
        start_time = time.time()
        try:
            segments, info = self.model.transcribe(audio, beam_size=5)
            transcribed_segments = []
            full_text = ""
            for segment in segments:
                transcribed_segments.append({
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text
                })
                full_text += segment.text + " "
            
            duration = time.time() - start_time
            
            return {
                "text": full_text.strip(),
                "language": info.language,
                "confidence": info.language_probability,
                "segments": transcribed_segments,
                "duration_ms": duration * 1000
            }
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return {"error": str(e)}

    def detect_language(self, audio: np.ndarray) -> dict:
        if not self._is_loaded or self.model is None:
            return {"error": "Model not loaded."}
            
        try:
            # We can use a short transcribe or just use the model's language detection if exposed.
            # faster-whisper expose detect_language? 
            # Yes, model.detect_language(audio) or just run transcribe with a short segment.
            # Fallback to transcribe if detect_language is not directly accessible this way:
            segments, info = self.model.transcribe(audio, beam_size=1)
            return {
                "language": info.language,
                "confidence": info.language_probability
            }
        except Exception as e:
            logger.error(f"Language detection error: {e}")
            return {"error": str(e)}
