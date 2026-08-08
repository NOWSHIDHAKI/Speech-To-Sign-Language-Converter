import asyncio
import numpy as np
import logging

try:
    import sounddevice as sd
except ImportError:
    sd = None

logger = logging.getLogger(__name__)

class AudioRecorder:
    """
    Audio recorder using sounddevice for real-time capture.
    Works asynchronously and provides numpy arrays via callback.
    """
    def __init__(self, sample_rate: int = 16000, channels: int = 1, chunk_duration: float = 0.5):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_duration = chunk_duration
        self._is_recording = False
        self._is_paused = False
        self.level = 0.0
        self.stream = None
        self.loop = None
        self._callback = None

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    @property
    def is_paused(self) -> bool:
        return self._is_paused

    async def start(self, callback):
        """Start recording and call the callback with chunks of audio."""
        if sd is None:
            logger.error("sounddevice is not installed. Cannot record.")
            return

        if self._is_recording:
            return

        self._callback = callback
        self.loop = asyncio.get_running_loop()
        self._is_recording = True
        self._is_paused = False

        chunk_samples = int(self.sample_rate * self.chunk_duration)

        def audio_callback(indata, frames, time_info, status):
            if status:
                logger.warning(f"Audio stream status: {status}")
            
            if self._is_paused or not self._is_recording:
                return

            audio_data = indata.copy().flatten()
            
            # Calculate RMS level (0 to 1)
            if len(audio_data) > 0:
                rms = np.sqrt(np.mean(np.square(audio_data)))
                self.level = min(1.0, float(rms * 10)) # Scale roughly
            else:
                self.level = 0.0

            if self._callback and self.loop:
                asyncio.run_coroutine_threadsafe(self._callback(audio_data), self.loop)

        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='float32',
                blocksize=chunk_samples,
                callback=audio_callback
            )
            self.stream.start()
        except Exception as e:
            logger.error(f"Error starting audio stream: {e}")
            self._is_recording = False

    async def stop(self):
        """Stop recording."""
        self._is_recording = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        self.level = 0.0

    def pause(self):
        """Pause recording."""
        self._is_paused = True

    def resume(self):
        """Resume recording."""
        self._is_paused = False

    def clear(self):
        """Clear any internal buffers if needed."""
        self.level = 0.0
