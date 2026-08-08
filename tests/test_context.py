import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.nlp.context_manager import ConversationContext

def test_add_and_retrieve():
    ctx = ConversationContext(max_length=5)
    ctx.add("Hello world", ["HELLO", "WORLD"])
    items = ctx.get_context()
    assert len(items) == 1
    assert items[0]['text'] == "Hello world"
    assert items[0]['gloss'] == ["HELLO", "WORLD"]

def test_max_length():
    ctx = ConversationContext(max_length=2)
    ctx.add("Sentence 1", ["S1"])
    ctx.add("Sentence 2", ["S2"])
    ctx.add("Sentence 3", ["S3"])
    items = ctx.get_context()
    assert len(items) == 2
    assert items[0]['text'] == "Sentence 2"
    assert items[1]['text'] == "Sentence 3"

def test_clear():
    ctx = ConversationContext()
    ctx.add("Test", ["TEST"])
    ctx.clear()
    assert len(ctx.get_context()) == 0

def test_get_context_text():
    ctx = ConversationContext()
    ctx.add("Hello", ["HELLO"])
    ctx.add("World", ["WORLD"])
    assert ctx.get_context_text() == "Hello World"
