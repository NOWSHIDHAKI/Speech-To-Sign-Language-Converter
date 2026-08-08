from typing import Optional, List, Dict
from app.database.repository import Repository

class PersonalVocabulary:
    """Manages user's personal vocabulary via database repository."""
    
    def __init__(self, repository: Repository):
        self.repo = repository

    def add(self, word: str, gloss: str, preferred_animation: Optional[str] = None, variant: Optional[str] = None, notes: Optional[str] = None) -> dict:
        return self.repo.save_vocabulary(word, gloss, preferred_animation, variant, notes)

    def update(self, vocab_id: int, **kwargs) -> bool:
        return self.repo.update_vocabulary(vocab_id, **kwargs)

    def delete(self, vocab_id: int) -> bool:
        return self.repo.delete_vocabulary(vocab_id)

    def search(self, query: str) -> List[dict]:
        vocabs = self.get_all()
        query = query.lower()
        return [v for v in vocabs if query in v.get('word', '').lower() or query in v.get('gloss', '').lower()]

    def get_all(self) -> List[dict]:
        return self.repo.get_vocabularies()

    def get_by_word(self, word: str) -> Optional[dict]:
        vocabs = self.get_all()
        for v in vocabs:
            if v.get('word', '').lower() == word.lower():
                return v
        return None
