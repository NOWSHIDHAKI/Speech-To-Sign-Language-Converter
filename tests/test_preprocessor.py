import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.nlp.preprocessor import TextPreprocessor

def test_basic_preprocess():
    p = TextPreprocessor()
    result = p.preprocess('Hello  World ')
    assert result['normalized'] == 'hello world'

def test_contraction_expansion():
    p = TextPreprocessor()
    result = p.preprocess("Don't worry, I'm here.")
    assert result['normalized'] == 'do not worry i am here'

def test_filler_word_removal():
    p = TextPreprocessor()
    result = p.preprocess("um like yeah I think so")
    assert 'um' not in result['normalized']
    assert 'like' not in result['normalized']

def test_punctuation_handling():
    p = TextPreprocessor()
    result = p.preprocess("Hello, world! How are you?")
    assert result['normalized'] == 'hello world how are you?'

def test_empty_input():
    p = TextPreprocessor()
    result = p.preprocess("")
    assert result['normalized'] == ''

def test_already_clean_input():
    p = TextPreprocessor()
    result = p.preprocess("clean text here")
    assert result['normalized'] == 'clean text here'
