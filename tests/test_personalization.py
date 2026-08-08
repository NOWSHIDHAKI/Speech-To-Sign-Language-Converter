import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import tempfile
from app.database.database import DatabaseManager
from app.database.repository import Repository
from app.personalization.feedback import FeedbackManager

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

def test_add_and_get_corrections(repo):
    fm = FeedbackManager(repo)
    fm.add_feedback(gloss="HELLO", correct=False, correction="NAMASTE", context="greeting")
    corrections = fm.get_corrections()
    assert len(corrections) == 1
    assert corrections[0]['original_gloss'] == "HELLO"
    assert corrections[0]['corrected_gloss'] == "NAMASTE"

def test_apply_corrections(repo):
    fm = FeedbackManager(repo)
    fm.add_feedback(gloss="SCHOOL", correct=False, correction="COLLEGE", context="education")
    result = fm.apply_corrections(["I", "GO", "SCHOOL"])
    assert result == ["I", "GO", "COLLEGE"]

def test_get_stats(repo):
    fm = FeedbackManager(repo)
    fm.add_feedback(gloss="TEST", correct=False, correction="CORRECTED")
    stats = fm.get_stats()
    assert stats['corrections_count'] == 1
