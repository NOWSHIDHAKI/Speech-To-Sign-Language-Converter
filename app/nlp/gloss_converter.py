from abc import ABC, abstractmethod
import re

class BaseGlossConverter(ABC):
    @abstractmethod
    def convert(self, text: str, context: list = None, language: str = 'en', domain: str = 'general') -> dict:
        pass

class RuleBasedGlossConverter(BaseGlossConverter):
    """
    Converts English text to ISL gloss using rule-based transformations.
    """
    def __init__(self):
        self.articles = {'a', 'an', 'the'}
        self.copulas = {'is', 'am', 'are', 'was', 'were'}
        self.time_markers = {'tomorrow', 'yesterday', 'today', 'morning', 'evening', 'night'}
        self.question_words = {'what', 'when', 'where', 'who', 'why', 'how'}
        self.prepositions = {'to', 'at', 'in', 'on', 'for', 'with'}
        self.pronouns = {'i', 'you', 'he', 'she', 'we', 'they', 'it'}

    def convert(self, text: str, context: list = None, language: str = 'en', domain: str = 'general') -> dict:
        # Simplistic tokenization, assuming preprocessed text
        tokens = text.split()
        
        time_tokens = []
        question_tokens = []
        core_tokens = []
        has_not = False
        
        for token in tokens:
            t = token.lower().strip('?')
            if t in self.time_markers:
                time_tokens.append(t.upper())
            elif t in self.question_words:
                question_tokens.append(t.upper())
            elif t == 'not' or t == "n't":
                has_not = True
            elif t not in self.articles and t not in self.copulas and t not in self.prepositions:
                core_tokens.append(t.upper())
                
        # Subject-Object-Verb basic reordering (very naive heuristic)
        # Assuming English is SVO, we just put verb at the end. We'd need POS tagging for true SOV.
        # For this rule-based demo, we just apply the specific required rules.
        
        gloss = []
        
        # Rule 4: Time markers at the beginning
        gloss.extend(time_tokens)
        
        # Add core tokens
        gloss.extend(core_tokens)
        
        # Rule 6: Negation
        if has_not:
            gloss.append('NOT')
            
        # Rule 5: Question words at the end
        gloss.extend(question_tokens)
        
        confidence = 0.8 if len(gloss) > 0 else 0.0
        
        return {
            "gloss": gloss,
            "confidence": confidence,
            "rules_applied": ["Remove articles", "Remove copulas", "Time to beginning", "Questions to end"]
        }

def GlossConverter():
    """Factory for the default gloss converter."""
    return RuleBasedGlossConverter()
