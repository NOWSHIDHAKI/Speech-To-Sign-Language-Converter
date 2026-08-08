from typing import List, Optional
from app.database.repository import Repository
from app.config import settings

class FeedbackManager:
    """Manages user feedback and personalization of translations."""

    def __init__(self, repository: Repository):
        self.repo = repository
        
    def add_feedback(self, gloss: str, correct: bool, correction: Optional[str] = None, context: Optional[str] = None) -> None:
        """Record user feedback. If incorrect and correction provided, save rule."""
        if not correct and correction:
            self.repo.save_correction(original_gloss=gloss, corrected_gloss=correction, context=context)
            
    def get_corrections(self) -> List[dict]:
        """Get all applied corrections."""
        return self.repo.get_corrections()
        
    def get_correction_for(self, gloss: str) -> Optional[str]:
        """Check if user has a correction for this gloss."""
        corrections = self.get_corrections()
        for c in corrections:
            if c.get('original_gloss', '').lower() == gloss.lower():
                return c.get('corrected_gloss')
        return None
        
    def apply_corrections(self, glosses: List[str]) -> List[str]:
        """Apply user corrections to a list of glosses."""
        if not settings.personalization_enabled:
            return glosses
            
        corrected_list = []
        for gloss in glosses:
            corrected = self.get_correction_for(gloss)
            if corrected:
                corrected_list.extend(corrected.split())
            else:
                corrected_list.append(gloss)
        return corrected_list
        
    def get_stats(self) -> dict:
        """Get feedback statistics."""
        corrections = self.get_corrections()
        # Mock stats since we only store corrections in DB, not raw feedback events in this minimal setup.
        # A more complex setup would query a feedback table.
        return {
            'total_feedback': len(corrections),
            'positive': 0,
            'negative': len(corrections),
            'corrections_count': len(corrections)
        }
