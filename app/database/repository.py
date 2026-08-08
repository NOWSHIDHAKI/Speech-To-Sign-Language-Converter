import json
from typing import List, Dict, Optional, Any
from app.database.database import DatabaseManager
from app.database.models import (
    Session, Transcript, UserSettings, PersonalVocabularyDB,
    Correction, PerformanceMetric
)
from datetime import datetime

class Repository:
    """Handles all database CRUD operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    # Transcripts
    def save_transcript(self, session_id: Optional[int], speech_text: str, detected_language: str,
                        normalized_text: str, gloss: List[str], confidence: float,
                        domain: str, latency_ms: float, correction: Optional[str] = None) -> int:
        with self.db.get_session() as session:
            t = Transcript(
                session_id=session_id,
                speech_text=speech_text,
                detected_language=detected_language,
                normalized_text=normalized_text,
                gloss=json.dumps(gloss),
                confidence=confidence,
                domain=domain,
                latency_ms=latency_ms,
                correction=correction
            )
            session.add(t)
            session.flush()
            return t.id

    def get_transcripts(self, limit: int = 100, offset: int = 0) -> List[dict]:
        with self.db.get_session() as session:
            transcripts = session.query(Transcript).order_by(Transcript.timestamp.desc()).limit(limit).offset(offset).all()
            return [self._to_dict(t) for t in transcripts]

    def get_transcript(self, t_id: int) -> Optional[dict]:
        with self.db.get_session() as session:
            t = session.query(Transcript).filter(Transcript.id == t_id).first()
            return self._to_dict(t) if t else None
            
    def delete_transcript(self, t_id: int) -> bool:
        with self.db.get_session() as session:
            t = session.query(Transcript).filter(Transcript.id == t_id).first()
            if t:
                session.delete(t)
                return True
            return False

    # Sessions
    def save_session(self, domain: str = 'general') -> int:
        with self.db.get_session() as session:
            s = Session(domain=domain)
            session.add(s)
            session.flush()
            return s.id
            
    def get_sessions(self, limit: int = 50) -> List[dict]:
        with self.db.get_session() as session:
            sessions = session.query(Session).order_by(Session.started_at.desc()).limit(limit).all()
            return [self._to_dict(s) for s in sessions]
            
    def update_session(self, s_id: int, total_utterances: int, end_session: bool = False) -> bool:
        with self.db.get_session() as session:
            s = session.query(Session).filter(Session.id == s_id).first()
            if s:
                s.total_utterances = total_utterances
                if end_session:
                    s.ended_at = datetime.utcnow()
                return True
            return False
            
    def delete_session(self, s_id: int) -> bool:
        with self.db.get_session() as session:
            s = session.query(Session).filter(Session.id == s_id).first()
            if s:
                session.delete(s)
                return True
            return False

    # Settings
    def save_setting(self, key: str, value: str) -> None:
        with self.db.get_session() as session:
            setting = session.query(UserSettings).filter(UserSettings.key == key).first()
            if setting:
                setting.value = value
            else:
                session.add(UserSettings(key=key, value=value))

    def get_setting(self, key: str) -> Optional[str]:
        with self.db.get_session() as session:
            setting = session.query(UserSettings).filter(UserSettings.key == key).first()
            return setting.value if setting else None

    def get_all_settings(self) -> dict:
        with self.db.get_session() as session:
            settings = session.query(UserSettings).all()
            return {s.key: s.value for s in settings}

    # Vocabulary
    def save_vocabulary(self, word: str, gloss: str, preferred_animation: Optional[str] = None,
                        variant: Optional[str] = None, notes: Optional[str] = None) -> dict:
        with self.db.get_session() as session:
            v = PersonalVocabularyDB(
                word=word, gloss=gloss, preferred_animation=preferred_animation,
                preferred_variant=variant, notes=notes
            )
            session.add(v)
            session.flush()
            return self._to_dict(v)

    def get_vocabularies(self) -> List[dict]:
        with self.db.get_session() as session:
            vocabs = session.query(PersonalVocabularyDB).all()
            return [self._to_dict(v) for v in vocabs]

    def update_vocabulary(self, vocab_id: int, **kwargs) -> bool:
        with self.db.get_session() as session:
            v = session.query(PersonalVocabularyDB).filter(PersonalVocabularyDB.id == vocab_id).first()
            if v:
                for key, value in kwargs.items():
                    if hasattr(v, key):
                        setattr(v, key, value)
                return True
            return False

    def delete_vocabulary(self, vocab_id: int) -> bool:
        with self.db.get_session() as session:
            v = session.query(PersonalVocabularyDB).filter(PersonalVocabularyDB.id == vocab_id).first()
            if v:
                session.delete(v)
                return True
            return False

    # Corrections
    def save_correction(self, original_gloss: str, corrected_gloss: str, context: Optional[str] = None) -> int:
        with self.db.get_session() as session:
            c = Correction(original_gloss=original_gloss, corrected_gloss=corrected_gloss, context=context)
            session.add(c)
            session.flush()
            return c.id

    def get_corrections(self) -> List[dict]:
        with self.db.get_session() as session:
            corrections = session.query(Correction).filter(Correction.applied == True).all()
            return [self._to_dict(c) for c in corrections]

    # Metrics
    def save_metric(self, stage: str, duration_ms: float, session_id: Optional[int] = None) -> int:
        with self.db.get_session() as session:
            m = PerformanceMetric(stage=stage, duration_ms=duration_ms, session_id=session_id)
            session.add(m)
            session.flush()
            return m.id

    def get_metrics(self, stage: Optional[str] = None, limit: int = 100) -> List[dict]:
        with self.db.get_session() as session:
            q = session.query(PerformanceMetric)
            if stage:
                q = q.filter(PerformanceMetric.stage == stage)
            metrics = q.order_by(PerformanceMetric.timestamp.desc()).limit(limit).all()
            return [self._to_dict(m) for m in metrics]
            
    def get_metric_stats(self, stage: str) -> dict:
        import numpy as np
        metrics = self.get_metrics(stage=stage, limit=1000)
        if not metrics:
            return {}
        durations = [m['duration_ms'] for m in metrics]
        return {
            'count': len(durations),
            'avg': sum(durations)/len(durations),
            'min': min(durations),
            'max': max(durations),
            'p50': float(np.percentile(durations, 50)),
            'p95': float(np.percentile(durations, 95))
        }

    # History
    def clear_history(self) -> bool:
        with self.db.get_session() as session:
            session.query(Transcript).delete()
            session.query(Session).delete()
            return True

    def export_history(self) -> List[dict]:
        with self.db.get_session() as session:
            transcripts = session.query(Transcript).order_by(Transcript.timestamp.asc()).all()
            return [self._to_dict(t) for t in transcripts]

    def _to_dict(self, obj: Any) -> dict:
        if not obj:
            return {}
        return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
