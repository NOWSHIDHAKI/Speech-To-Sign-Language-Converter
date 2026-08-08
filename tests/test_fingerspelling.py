import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.animation.fingerspelling import Fingerspeller

def test_spell_word():
    speller = Fingerspeller()
    letters = speller.spell("hello")
    assert [x['letter'] for x in letters] == ["H", "E", "L", "L", "O"]

def test_single_letter():
    speller = Fingerspeller()
    letters = speller.spell("a")
    assert len(letters) == 1
    assert letters[0]['letter'] == "A"

def test_digit():
    speller = Fingerspeller()
    letters = speller.spell("123")
    assert [x['letter'] for x in letters] == ["1", "2", "3"]

def test_case_insensitivity():
    speller = Fingerspeller()
    letters = speller.spell("TeSt")
    assert [x['letter'] for x in letters] == ["T", "E", "S", "T"]

def test_empty_string():
    speller = Fingerspeller()
    assert speller.spell("") == []
