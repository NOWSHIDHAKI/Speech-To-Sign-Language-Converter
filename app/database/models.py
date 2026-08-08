from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, Integer, Boolean, DateTime, Text, JSON
from datetime import datetime
from typing import Optional

class Base(DeclarativeBase):
    pass

class Session(Base):
    __tablename__ = 'sessions'
    id: Mapped[int] = mapped_column(primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    domain: Mapped[str] = mapped_column(String(50), default='general')
    total_utterances: Mapped[int] = mapped_column(Integer, default=0)

class Transcript(Base):
    __tablename__ = 'transcripts'
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    speech_text: Mapped[str] = mapped_column(Text)
    detected_language: Mapped[str] = mapped_column(String(50))
    normalized_text: Mapped[str] = mapped_column(Text)
    gloss: Mapped[str] = mapped_column(Text)  # JSON string of gloss list
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    domain: Mapped[str] = mapped_column(String(50), default='general')
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    correction: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class UserSettings(Base):
    __tablename__ = 'user_settings'
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(String(500))

class GestureMetadataDB(Base):
    __tablename__ = 'gesture_metadata'
    gloss: Mapped[str] = mapped_column(String(100), primary_key=True)
    animation: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    language: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    variant: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    validation_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    review_source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    duration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True) # JSON array
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

class PersonalVocabularyDB(Base):
    __tablename__ = 'personal_vocabulary'
    id: Mapped[int] = mapped_column(primary_key=True)
    word: Mapped[str] = mapped_column(String(100))
    gloss: Mapped[str] = mapped_column(String(100))
    preferred_animation: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    preferred_variant: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Correction(Base):
    __tablename__ = 'corrections'
    id: Mapped[int] = mapped_column(primary_key=True)
    original_gloss: Mapped[str] = mapped_column(String(100))
    corrected_gloss: Mapped[str] = mapped_column(String(100))
    context: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    applied: Mapped[bool] = mapped_column(Boolean, default=True)

class PerformanceMetric(Base):
    __tablename__ = 'performance_metrics'
    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    stage: Mapped[str] = mapped_column(String(50))
    duration_ms: Mapped[float] = mapped_column(Float)
    session_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
