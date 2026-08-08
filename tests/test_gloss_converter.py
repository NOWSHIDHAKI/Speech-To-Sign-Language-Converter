import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.nlp.gloss_converter import RuleBasedGlossConverter

def test_simple_sentence():
    converter = RuleBasedGlossConverter()
    result = converter.convert("I am going to school tomorrow")
    assert "TOMORROW" in result["gloss"][0]

def test_question():
    converter = RuleBasedGlossConverter()
    result = converter.convert("What is your name")
    assert "WHAT" in result["gloss"][-1]

def test_negation():
    converter = RuleBasedGlossConverter()
    result = converter.convert("I do not want")
    assert "NOT" in result["gloss"]

def test_article_removal():
    converter = RuleBasedGlossConverter()
    result = converter.convert("The school is big")
    assert "THE" not in result["gloss"]
    assert "SCHOOL" in result["gloss"]

def test_copula_removal():
    converter = RuleBasedGlossConverter()
    result = converter.convert("He is good")
    assert "IS" not in result["gloss"]
    assert "HE" in result["gloss"]
    assert "GOOD" in result["gloss"]

def test_empty_input():
    converter = RuleBasedGlossConverter()
    result = converter.convert("")
    assert result["gloss"] == []
