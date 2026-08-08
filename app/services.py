"""Service registry for the application."""

class ServiceRegistry:
    """Global service registry - stores initialized services for access across modules."""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._services = {}
        return cls._instance
    
    def register(self, name: str, service):
        self._services[name] = service
    
    def get(self, name: str):
        return self._services.get(name)
    
    @property
    def whisper(self): return self.get('whisper')
    @property
    def dictionary(self): return self.get('dictionary')
    @property
    def animation_manager(self): return self.get('animation_manager')
    @property
    def preprocessor(self): return self.get('preprocessor')
    @property
    def context_manager(self): return self.get('context_manager')
    @property
    def gloss_converter(self): return self.get('gloss_converter')
    @property
    def language_detector(self): return self.get('language_detector')
    @property
    def code_mix_detector(self): return self.get('code_mix_detector')
    @property
    def repository(self): return self.get('repository')
    @property
    def metrics(self): return self.get('metrics')
    @property
    def feedback_manager(self): return self.get('feedback_manager')
    @property
    def demo_manager(self): return self.get('demo_manager')
    @property
    def db_manager(self): return self.get('db_manager')

services = ServiceRegistry()
