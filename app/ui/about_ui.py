from nicegui import ui
from app.ui.layout import create_layout

@ui.page('/about')
def about_page():
    create_layout('About')
    
    with ui.column().classes('w-full max-w-4xl mx-auto p-6'):
        ui.label('AI-Powered Speech to Indian Sign Language Converter').classes('text-3xl font-bold text-center w-full mb-2')
        ui.label('Real-time, offline-first, context-aware speech-to-ISL translation with adaptive 3D signing').classes('text-xl text-center text-gray-600 dark:text-gray-400 w-full mb-8')
        
        ui.label('Version: 1.0.0-beta').classes('font-mono text-center w-full mb-8')
        
        with ui.card().classes('w-full p-6 mb-6'):
            ui.label('Purpose').classes('text-2xl font-bold border-b pb-2 mb-4')
            ui.label('This application aims to improve communication between hearing individuals and Deaf/hard-of-hearing users by providing a real-time bridge from spoken language to Indian Sign Language (ISL).').classes('text-lg')
            
        with ui.card().classes('w-full p-6 mb-6 bg-blue-50 dark:bg-blue-900/30 border-l-4 border-blue-500'):
            ui.label('Linguistic Statement').classes('text-xl font-bold mb-2')
            ui.markdown('**Sign languages are independent natural languages.** This application does not treat sign language as simple word-for-word translation. ISL has its own grammar, syntax, and linguistic structure that differs fundamentally from spoken languages.')

        with ui.card().classes('w-full p-6 mb-6'):
            ui.label('How It Works').classes('text-2xl font-bold border-b pb-2 mb-4')
            ui.markdown('''
            The application operates entirely offline through a multi-stage pipeline:
            
            1. **Microphone** → Voice Activity Detection
            2. **Speech Recognition** → Faster-Whisper model
            3. **Text Processing** → NLP extraction and context management
            4. **Language Translation** → English/Hindi text to ISL Gloss
            5. **Gesture Lookup** → Mapping glosses to verified 3D animations
            6. **Animation Engine** → Rendering 3D avatars via Three.js/NiceGUI
            ''').classes('text-lg')

        with ui.card().classes('w-full p-6 mb-6'):
            ui.label('Technology & Limitations').classes('text-2xl font-bold border-b pb-2 mb-4')
            ui.markdown('''
            **Core Tech:**
            - Frontend/Backend: Python & NiceGUI
            - Speech: Faster-Whisper
            - Architecture: Offline-first SQLite database
            
            **Current Limitations:**
            - Translation relies on rule-based gloss conversion (not yet neural).
            - The gesture dictionary currently contains demo entries. Placeholder animations are used where real `.glb` assets are missing.
            - Sign-to-speech functionality is planned for Version 2.
            ''').classes('text-lg')
            
        with ui.card().classes('w-full p-6 mb-6'):
            ui.label('Validation & Accessibility').classes('text-2xl font-bold border-b pb-2 mb-4')
            ui.markdown('''
            - **Demo vs Verified:** Demo entries are clearly marked. No unverified animation is presented as verified ISL.
            - **Accessibility:** Designed with keyboard navigation, screen reader support, high contrast mode, and adjustable UI elements.
            ''').classes('text-lg')

        ui.label('© 2023-2024 Speech to ISL Project. Open Source under MIT License.').classes('text-sm text-center text-gray-500 w-full mt-8')
