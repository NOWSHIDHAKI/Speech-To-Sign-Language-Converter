import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import tempfile
from app.database.database import DatabaseManager
from app.database.repository import Repository

@pytest.fixture
def repo():
    db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    db_file.close()
    db = DatabaseManager(f"sqlite:///{db_file.name}")
    db.init_db()
    r = Repository(db)
    yield r
    try:
        os.remove(db_file.name)
    except Exception:
        pass

def test_init_db(repo):
    assert repo is not None

def test_save_and_get_transcript(repo):
    t_id = repo.save_transcript(
        session_id=None,
        speech_text="Hello world",
        detected_language="en",
        normalized_text="hello world",
        gloss=["HELLO", "WORLD"],
        confidence=0.95,
        domain="general",
        latency_ms=120.0
    )
    assert t_id is not None
    transcripts = repo.get_transcripts()
    assert len(transcripts) == 1
    assert transcripts[0]['speech_text'] == "Hello world"

def test_save_and_get_session(repo):
    s_id = repo.save_session(domain="education")
    assert s_id is not None
    sessions = repo.get_sessions()
    assert len(sessions) == 1

def test_save_and_get_setting(repo):
    repo.save_setting("theme", "dark")
    val = repo.get_setting("theme")
    assert val == "dark"

def test_save_and_get_vocabulary(repo):
    v = repo.save_vocabulary(word="college", gloss="COLLEGE", notes="work")
    assert v['word'] == "college"
    vocabs = repo.get_vocabularies()
    assert len(vocabs) == 1

def test_delete_transcript(repo):
    t_id = repo.save_transcript(None, "test", "en", "test", ["TEST"], 0.9, "general", 50.0)
    assert repo.delete_transcript(t_id) is True
    assert len(repo.get_transcripts()) == 0

def test_clear_history(repo):
    repo.save_transcript(None, "test 1", "en", "test 1", ["TEST1"], 0.9, "general", 50.0)
    repo.clear_history()
    assert len(repo.get_transcripts()) == 0
