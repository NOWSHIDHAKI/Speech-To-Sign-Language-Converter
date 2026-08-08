import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    # Whisper
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    
    # Audio
    sample_rate: int = 16000
    channels: int = 1
    chunk_duration: float = 0.5
    vad_threshold: float = 0.01
    vad_min_speech_duration: float = 0.3
    
    # Language
    default_language: str = "auto"
    supported_languages: List[str] = ["en", "hi", "te", "hinglish", "te-en"]
    
    # Context
    context_enabled: bool = True
    context_max_length: int = 10
    
    # Animation
    animation_speed: float = 1.0
    auto_play: bool = True
    
    # Privacy
    offline_mode: bool = True
    save_history: bool = True
    save_audio: bool = False
    
    # Personalization
    personalization_enabled: bool = True
    
    # Domain
    default_domain: str = "general"
    
    # Database
    database_url: str = "sqlite:///data/speech_to_isl.db"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8080
    title: str = "AI-Powered Speech to ISL"
    
    # Data paths
    data_dir: str = "data"
    models_dir: str = "models"
    assets_dir: str = "assets"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
