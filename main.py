#!/usr/bin/env python3
"""AI-Powered Speech to Indian Sign Language Converter - Main Entry Point."""

import logging
import os
import sys
from pathlib import Path
from fastapi import Request
from fastapi.responses import JSONResponse
# Alias NiceGUI's app instance as nicegui_app to avoid collision with local app/ package
from nicegui import app as nicegui_app, ui

# Set up logging first
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('speech_to_isl')

# Ensure the project root is in path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Create required directories
def create_directories():
    dirs = [
        'data',
        'models',
        'assets/animations'
    ]
    for d in dirs:
        dir_path = Path(project_root) / d
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Ensured directory exists: {dir_path}")

create_directories()

from app.config import settings
from app.services import services

logger.info('Initializing Speech to ISL Converter...')

# 1. Database
from app.database.database import DatabaseManager
from app.database.repository import Repository
try:
    db_manager = DatabaseManager()
    db_manager.init_db()
    repository = Repository(db_manager)
    services.register('db_manager', db_manager)
    services.register('repository', repository)
    logger.info('Database initialized')
except Exception as e:
    logger.error(f'Failed to initialize database: {e}')

# 2. Dictionary & Animation
from app.dictionary.gesture_dictionary import GestureDictionary
from app.animation.manager import AnimationManager
try:
    dictionary = GestureDictionary()
    animation_manager = AnimationManager(dictionary)
    services.register('dictionary', dictionary)
    services.register('animation_manager', animation_manager)
    logger.info(f'Gesture dictionary loaded: {len(dictionary.get_all())} signs')
except Exception as e:
    logger.error(f'Failed to initialize dictionary/animation: {e}')

# 3. NLP Pipeline
from app.nlp.preprocessor import TextPreprocessor
from app.nlp.context_manager import ConversationContext
from app.nlp.gloss_converter import GlossConverter
from app.language.detector import LanguageDetector
from app.language.code_mix import CodeMixDetector
try:
    preprocessor = TextPreprocessor()
    context_manager = ConversationContext()
    gloss_converter = GlossConverter()
    language_detector = LanguageDetector()
    code_mix_detector = CodeMixDetector()
    services.register('preprocessor', preprocessor)
    services.register('context_manager', context_manager)
    services.register('gloss_converter', gloss_converter)
    services.register('language_detector', language_detector)
    services.register('code_mix_detector', code_mix_detector)
    logger.info('NLP pipeline initialized')
except Exception as e:
    logger.error(f'Failed to initialize NLP pipeline: {e}')

# 4. Speech (lazy - load model on demand)
from app.speech.whisper_engine import WhisperEngine
try:
    whisper_engine = WhisperEngine()
    services.register('whisper', whisper_engine)
    # Try to load whisper model in background
    try:
        whisper_engine.load_model(
            model_name=settings.whisper_model,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type
        )
    except Exception as e:
        logger.warning(f'Could not load Whisper model: {e}. Speech recognition will be unavailable.')
except ImportError:
    logger.warning("Whisper Engine module not found or failed to import. Speech recognition unavailable.")

# 5. Performance & Personalization
from app.performance.metrics import PerformanceMetrics
from app.personalization.feedback import FeedbackManager
try:
    metrics = PerformanceMetrics(repository=services.repository)
    feedback_manager = FeedbackManager(repository=services.repository)
    services.register('metrics', metrics)
    services.register('feedback_manager', feedback_manager)
    logger.info('Performance metrics and feedback manager initialized')
except Exception as e:
    logger.error(f'Failed to initialize metrics/feedback: {e}')

# 6. Demo
from app.demo.demo_data import DemoManager
try:
    demo_manager = DemoManager()
    services.register('demo_manager', demo_manager)
    logger.info('Demo manager initialized')
except Exception as e:
    logger.error(f'Failed to initialize demo manager: {e}')


# 7. Import all UI page modules (registers @ui.page routes)
try:
    import app.ui.dashboard
    import app.ui.translator
    import app.ui.dictionary_ui
    import app.ui.vocabulary_ui
    import app.ui.history_ui
    import app.ui.learning_ui
    import app.ui.evaluation_ui
    import app.ui.settings_ui
    import app.ui.privacy_ui
    import app.ui.about_ui
    logger.info('UI pages loaded successfully')
except ImportError as e:
    logger.warning(f'Failed to import some UI pages: {e}')


# 8. API Endpoints (All consistently using nicegui_app)
@nicegui_app.get('/api/health')
async def api_health():
    is_whisper_loaded = False
    if services.whisper:
        try:
            is_whisper_loaded = services.whisper.is_loaded
        except AttributeError:
            pass
    return {
        'status': 'ok',
        'whisper_loaded': is_whisper_loaded,
        'dictionary_size': len(services.dictionary.get_all()) if services.dictionary else 0
    }

@nicegui_app.post('/api/translate')
async def api_translate(request: Request):
    data = await request.json()
    text = data.get('text', '')
    
    if not text:
        return JSONResponse({'error': 'No text provided'}, status_code=400)
        
    try:
        # Run through pipeline
        preprocessed = services.preprocessor.preprocess(text)
        normalized_text = preprocessed.get('normalized', text) if isinstance(preprocessed, dict) else text
        
        # gloss_converter.convert -> dict
        try:
            gloss_result = services.gloss_converter.convert(normalized_text, context=services.context_manager.get_context(), language='en', domain='general')
            gloss = gloss_result.get('gloss', [])
            confidence = gloss_result.get('confidence', 0.0)
        except Exception as e:
            logger.error(f'Gloss conversion failed: {e}')
            gloss = [normalized_text]
            confidence = 0.0
            
        return {
            'text': text,
            'normalized': normalized_text,
            'gloss': gloss,
            'confidence': confidence
        }
    except Exception as e:
        logger.error(f"Error in translation API: {e}")
        return JSONResponse({'error': str(e)}, status_code=500)

@nicegui_app.get('/api/dictionary')
async def api_dictionary():
    if not services.dictionary:
        return {'signs': [], 'stats': {}}
    return {
        'signs': services.dictionary.get_all(),
        'stats': services.dictionary.get_stats()
    }

@nicegui_app.get('/api/performance')
async def api_performance():
    if not services.metrics:
        return {'latency': 0, 'stats': {}}
    return {
        'latency': services.metrics.get_current_latency(),
        'stats': services.metrics.get_stats() if hasattr(services.metrics, 'get_stats') else {}
    }

@nicegui_app.get('/api/history')
async def api_history():
    if not services.repository:
        return {'transcripts': []}
    return {'transcripts': services.repository.get_transcripts(limit=50)}

@nicegui_app.post('/api/feedback')
async def api_feedback(request: Request):
    if not services.feedback_manager:
        return JSONResponse({'error': 'Feedback manager not available'}, status_code=503)
        
    data = await request.json()
    try:
        services.feedback_manager.add_feedback(data)
        return {'status': 'saved'}
    except Exception as e:
        logger.error(f"Failed to save feedback: {e}")
        return JSONResponse({'error': str(e)}, status_code=500)


# Run NiceGUI App
if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info(f"Starting Speech to ISL Converter UI at http://{settings.host}:{settings.port}")
    logger.info("=" * 50)
    
    ui.run(
        title=settings.title,
        host=settings.host,
        port=settings.port,
        dark=True,
        reload=False,
        show=True,
        favicon='🤟'
    )