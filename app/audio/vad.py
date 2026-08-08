import numpy as np
from typing import Optional

class VoiceActivityDetector:
    """
    Energy-based Voice Activity Detector.
    """
    def __init__(self, sample_rate: int = 16000, threshold: float = 0.01, min_speech_duration: float = 0.3, silence_duration: float = 0.5):
        self.sample_rate = sample_rate
        self.threshold = threshold
        self.min_speech_frames = int(min_speech_duration * sample_rate)
        self.silence_frames_threshold = int(silence_duration * sample_rate)
        
        self.reset()

    def reset(self):
        self.state = 'SILENCE'
        self.buffer = []
        self.current_silence_frames = 0
        self.current_speech_frames = 0

    def is_speech(self, audio_chunk: np.ndarray) -> bool:
        """Check if a chunk contains speech based on RMS energy."""
        if len(audio_chunk) == 0:
            return False
        rms = np.sqrt(np.mean(np.square(audio_chunk)))
        return rms > self.threshold

    def process(self, audio_chunk: np.ndarray) -> Optional[np.ndarray]:
        """
        Process incoming audio chunk and return a complete speech segment if detected.
        """
        has_speech = self.is_speech(audio_chunk)
        frames_in_chunk = len(audio_chunk)

        if self.state == 'SILENCE':
            if has_speech:
                self.state = 'SPEECH'
                self.buffer.append(audio_chunk)
                self.current_speech_frames += frames_in_chunk
        
        elif self.state == 'SPEECH':
            self.buffer.append(audio_chunk)
            if has_speech:
                self.current_speech_frames += frames_in_chunk
                self.current_silence_frames = 0
            else:
                self.current_silence_frames += frames_in_chunk
                if self.current_silence_frames > self.silence_frames_threshold:
                    self.state = 'TRAILING_SILENCE'

        if self.state == 'TRAILING_SILENCE':
            # Check if accumulated speech is long enough
            if self.current_speech_frames >= self.min_speech_frames:
                segment = np.concatenate(self.buffer)
                self.reset()
                return segment
            else:
                # False alarm
                self.reset()

        return None
