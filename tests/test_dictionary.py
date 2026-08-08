import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.dictionary.gesture_dictionary import GestureDictionary

def test_lookup_existing():
    d = GestureDictionary()
    entry = d.lookup("HELLO")
    assert entry is not None
    assert entry.get("gloss") == "HELLO"

def test_lookup_missing():
    d = GestureDictionary()
    assert d.lookup("NON_EXISTENT_GLOSS_XYZ") is None

def test_search():
    d = GestureDictionary()
    results = d.search("hello")
    assert isinstance(results, list)

def test_get_categories():
    d = GestureDictionary()
    cats = d.get_categories()
    assert isinstance(cats, list)

def test_add_and_delete():
    d = GestureDictionary()
    test_gloss = "TEST_GLOSS_UNIQUE"
    d.add(test_gloss, {"gloss": test_gloss, "category": "general", "validation_status": "demo"})
    assert d.lookup(test_gloss) is not None
    d.delete(test_gloss)
    assert d.lookup(test_gloss) is None

def test_get_stats():
    d = GestureDictionary()
    stats = d.get_stats()
    assert isinstance(stats, dict)
