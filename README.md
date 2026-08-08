# AI-Powered Speech to Indian Sign Language Converter

## Overview
- Real-time, offline-first, context-aware speech-to-ISL translation
- Converts live speech or typed text into Indian Sign Language (ISL) gloss and animated 3D signing
- Built entirely in Python using NiceGUI web framework
- Fully offline after installation

## Key Features
- Live microphone speech capture with Voice Activity Detection
- Faster-Whisper speech recognition (offline, local)
- Language detection: English, Hindi, Telugu, Hinglish (code-mixed)
- ISL-aware gloss conversion (not word-for-word translation)
- Gesture dictionary with validation metadata
- 3D avatar with animation queue and speed control
- Personal vocabulary and user corrections
- Conversation context tracking
- Domain-specific modes (Healthcare, Education, Emergency, etc.)
- Translation history with SQLite storage
- Performance metrics dashboard
- Learning mode for ISL education
- Demo mode (no microphone needed)
- Text-to-Sign input
- Privacy-first: all processing local

## Architecture
```text
MICROPHONE → VAD → WHISPER → LANGUAGE DETECTION → CODE-MIX → PREPROCESSING → CONTEXT → GLOSS → GESTURE RETRIEVAL → VALIDATION → ANIMATION QUEUE → 3D AVATAR → FEEDBACK → PERSONALIZATION
```

## Technology Stack
- Python 3.11+
- NiceGUI (web UI framework with FastAPI)
- Faster-Whisper (CTranslate2-based speech recognition)
- SQLAlchemy + SQLite (database)
- NumPy, SciPy (audio processing)
- sounddevice (microphone capture)
- Pydantic (configuration and validation)

## Project Structure
```text
speech_to_isl/
├── assets/
│   ├── animations/
│   │   └── default_avatar.glb
│   └── styles/
├── core/
│   ├── models/
│   ├── processing/
│   ├── services/
│   └── utils/
├── data/
│   ├── database/
│   └── dictionaries/
├── tests/
├── ui/
│   ├── components/
│   ├── pages/
│   └── layouts/
├── main.py
├── requirements.txt
└── .env
```

## Installation

### Prerequisites
- Python 3.11 or higher
- Working microphone (optional - demo mode works without)

### Windows
```bash
git clone <repo>
cd speech_to_isl
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Linux/macOS
```bash
git clone <repo>
cd speech_to_isl
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Whisper Model
- The first run downloads the Whisper model (~150MB for 'base')
- Models: tiny (~75MB), base (~150MB), small (~500MB)
- Configure in `.env`: `WHISPER_MODEL=base`
- After first download, works fully offline

## Running the Application
```bash
python main.py
```
- Opens browser at http://localhost:8080
- All pages accessible from sidebar navigation

## Pages
1. **Dashboard** - System overview, quick actions
2. **Translator** - Main translation interface (speech/text to ISL)
3. **Dictionary** - Browse and manage ISL gesture dictionary
4. **My Vocabulary** - Personal word-to-sign mappings
5. **History** - Translation history with replay
6. **Learn ISL** - Educational sign browser with speed control
7. **Evaluation** - Academic metrics dashboard
8. **Settings** - Configure whisper model, animation, privacy
9. **Privacy** - Data handling and offline mode details
10. **About** - Project info, ISL statement, limitations

## Demo Mode
To use the application without a microphone, navigate to the Translator page and toggle **Demo Mode**. You can select from predefined audio snippets or mock inputs to see the translation pipeline in action.

## Text-to-Sign
The Translator page features a **Text Input** tab. Type English text and click Translate to see the corresponding ISL sequence. Useful for testing or when speech input is unavailable.

## Adding Signs
To add new signs, edit the `data/dictionaries/gesture_dictionary.json` file. Ensure you provide the word, corresponding gloss, and map it to an animation file. You can also add validation metadata.

## Adding Animations
Place new 3D animation files (`.glb` or `.gltf`) in the `assets/animations/` directory. Ensure the animation names match the references in your gesture dictionary.

## Adding Vocabulary
Navigate to the **My Vocabulary** page to add personal word-to-sign mappings. These mappings override the default dictionary and are saved in your local SQLite database for future sessions.

## Changing Animation Speed
On the Translator and Learn ISL pages, use the speed slider to adjust the 3D avatar's signing speed from 0.5x (slow) to 2.0x (fast).

## Offline Operation
The application is designed to be fully offline after the initial setup. Once the Faster-Whisper model is downloaded during the first run, no internet connection is required for speech recognition, text processing, or avatar animation. All data is stored locally.

## Running Tests
To run the test suite:
```bash
python -m pytest tests/ -v
```

## Troubleshooting
### Microphone not working
- Check OS permissions for microphone access
- Ensure `sounddevice` is properly installed
- Try using demo mode or Text-to-Sign instead

### Whisper model not loading
- Check available disk space
- Try downloading the 'tiny' model instead of 'base'
- Ensure you have an active internet connection for the first download

### Other issues
- Check the console logs for detailed error messages
- Verify you are running Python 3.11 or newer
- Reinstall dependencies using `pip install -r requirements.txt --force-reinstall`

## Hardware Requirements
- **Minimum:** 4GB RAM, 2-core CPU
- **Recommended:** 8GB RAM, 4-core CPU
- **GPU:** Optional (CUDA support for significantly faster Whisper inference)

## Privacy
- **100% Local:** All processing happens locally on your machine
- **No Cloud Uploads:** No audio, text, or translation data is uploaded anywhere
- **Audio Privacy:** Audio recordings are not stored by default
- **History:** Translation history is stored securely in your local SQLite database

## ISL Limitations
- **Complex Grammar:** ISL is a complex natural language with its own grammar, not just English with hand signs.
- **Rule-Based:** This application uses rule-based gloss conversion, which may not capture full linguistic nuance compared to neural translation.
- **Demo Assets:** Current gesture entries are for demonstration and may not represent verified, natural ISL animations.
- **Regional Variations:** Sign languages vary significantly by region and context.
- **Not a Substitute:** This tool is not a substitute for learning ISL from native signers and certified instructors.

## Future Roadmap
- Transformer-based gloss translation model for better accuracy
- Integration of a fully validated ISL animation asset library
- Sign-to-speech module (camera → ISL recognition → text → speech)
- Support for additional Indian regional languages
- Mobile application version
- Community validation platform for signs

## ISL Statement
**Sign languages are independent natural languages. This application does not treat sign language as simple word-for-word translation. ISL has its own grammar, syntax, and linguistic structure.**

## License
MIT License

## API Endpoints
The following endpoints are exposed by the FastAPI backend (available at `http://localhost:8080/docs` if Swagger UI is enabled):
- `GET /api/health` - System health check
- `POST /api/translate` - Submit text/audio for translation
- `GET /api/dictionary` - Retrieve dictionary entries
- `POST /api/vocabulary` - Add personal vocabulary
- `GET /api/history` - Retrieve translation history
