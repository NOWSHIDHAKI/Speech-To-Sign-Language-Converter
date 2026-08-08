"""Main Translator Page — Speech/Text to ISL with real pipeline integration and articulated ISL 3D/SVG Avatar."""
from nicegui import ui
import asyncio
import time
import numpy as np
from .layout import create_layout, update_status
from app.animation.isl_avatar import generate_isl_avatar_svg, validate_sign_metadata, ISL_SIGN_DEFINITIONS, HANDSHAPE_PRESETS


def _get_services():
    """Lazy-import the service registry to avoid circular imports."""
    try:
        from app.services import services
        return services
    except Exception:
        return None


async def _run_pipeline(text: str, domain: str = 'general'):
    """Run text through the real NLP→Gloss→Gesture pipeline."""
    svc = _get_services()
    timings = {}

    # --- Preprocessing ---
    t0 = time.time()
    if svc and svc.preprocessor:
        pre = svc.preprocessor.preprocess(text)
        normalized = pre.get('normalized', text)
    else:
        normalized = text.strip()
    timings['preprocessing'] = (time.time() - t0) * 1000

    # --- Language detection ---
    t0 = time.time()
    lang_info = {'language': 'English', 'confidence': 0.9, 'is_code_mixed': False}
    if svc and svc.language_detector:
        lang_info = svc.language_detector.detect(text)
    timings['language_detection'] = (time.time() - t0) * 1000

    # Code-mix normalisation
    if lang_info.get('is_code_mixed') and svc and svc.code_mix_detector:
        mix = svc.code_mix_detector.detect(text)
        if mix.get('is_mixed'):
            normalized = svc.code_mix_detector.normalize(text)
            lang_info['language'] = mix.get('primary_language', lang_info['language'])

    # --- Gloss conversion ---
    t0 = time.time()
    if svc and svc.gloss_converter:
        gloss_result = svc.gloss_converter.convert(normalized, domain=domain)
    else:
        gloss_result = {'gloss': normalized.upper().split(), 'confidence': 0.5}
    timings['gloss_translation'] = (time.time() - t0) * 1000

    # --- Gesture retrieval ---
    t0 = time.time()
    glosses = gloss_result.get('gloss', [])
    animations = []
    gesture_match = 0
    if svc and svc.animation_manager:
        for g in glosses:
            anim = svc.animation_manager.get_animation(g)
            animations.append(anim)
            if anim.get('animation_file'):
                gesture_match += 1
    timings['gesture_retrieval'] = (time.time() - t0) * 1000
    gesture_match_pct = (gesture_match / len(glosses) * 100) if glosses else 0

    # --- Context ---
    if svc and svc.context_manager:
        svc.context_manager.add(text, glosses)

    # --- Personalization ---
    if svc and svc.feedback_manager:
        glosses = svc.feedback_manager.apply_corrections(glosses)

    # --- Metrics ---
    if svc and svc.metrics:
        for stage, ms in timings.items():
            svc.metrics.record(stage, ms)

    # --- History ---
    total_latency = sum(timings.values())
    if svc and svc.repository:
        try:
            svc.repository.save_transcript(
                session_id=None,
                speech_text=text,
                detected_language=lang_info.get('language', 'unknown'),
                normalized_text=normalized,
                gloss=glosses,
                confidence=gloss_result.get('confidence', 0),
                domain=domain,
                latency_ms=total_latency,
            )
        except Exception:
            pass

    overall = (
        lang_info.get('confidence', 0.9) * 0.25
        + gloss_result.get('confidence', 0.5) * 0.50
        + (gesture_match_pct / 100) * 0.25
    )

    return {
        'language': lang_info.get('language', 'Unknown'),
        'normalized': normalized,
        'glosses': glosses,
        'animations': animations,
        'metrics': {
            'speech': 95,
            'lang': round(lang_info.get('confidence', 0.9) * 100),
            'gloss': round(gloss_result.get('confidence', 0.5) * 100),
            'match': round(gesture_match_pct),
            'overall': round(overall * 100),
        },
        'timings': timings,
        'total_latency': total_latency,
    }


# ---------------------------------------------------------------------------

@ui.page('/translator')
def translator_page():
    """Main Translator Page — handles Speech, Text, and Demo inputs."""
    create_layout('Translator')

    # ── state ──
    state = {
        'is_recording': False,
        'demo_mode': False,
        'debug_mode': False,
        'transcript': '',
        'glosses': [],
        'current_idx': -1,
        'is_playing': False,
        'domain': 'General',
        'speed': 1.0,
    }

    # Audio recorder & VAD state
    from app.audio.recorder import AudioRecorder
    from app.audio.vad import VoiceActivityDetector

    recorder = AudioRecorder(sample_rate=16000, channels=1, chunk_duration=0.3)
    vad = VoiceActivityDetector(sample_rate=16000, threshold=0.01)
    audio_buffer = []

    # ── helpers ──
    async def process_input(text: str):
        if not text:
            return
        state['transcript'] = text
        with transcript_card:
            transcript_display.set_text(text)
        update_status('PROCESSING')
        await asyncio.sleep(0.05)

        result = await _run_pipeline(text, domain=state['domain'].lower())

        update_status('TRANSLATING')
        with translation_card:
            lang_badge.set_text(f"{result['language']} ({result['metrics']['lang']}%)")
            normalized_display.set_text(result['normalized'])

            gloss_container.clear()
            with gloss_container:
                for i, g in enumerate(result['glosses']):
                    if i > 0:
                        ui.icon('arrow_forward').classes('text-slate-400 self-center')
                    ui.chip(g).classes('text-md font-bold')

            speech_meter.set_value(result['metrics']['speech'] / 100)
            lang_meter.set_value(result['metrics']['lang'] / 100)
            gloss_meter.set_value(result['metrics']['gloss'] / 100)
            match_meter.set_value(result['metrics']['match'] / 100)
            overall_meter.set_value(result['metrics']['overall'] / 100)

        # animation queue setup
        state['glosses'] = result['glosses']
        state['current_idx'] = 0
        state['is_playing'] = True
        _update_avatar()
        update_status('SIGNING')

    def _update_avatar():
        idx = state['current_idx']
        gs = state['glosses']
        db_mode = state['debug_mode']

        if not gs or idx >= len(gs) or not state['is_playing']:
            with avatar_card:
                current_sign_label.set_text('CURRENT SIGN: (Idle)')
                avatar_display.set_content(generate_isl_avatar_svg('IDLE', db_mode, state['speed']))
                _update_debug_info('IDLE')
            update_status('READY')
            return

        current_gloss = gs[idx]
        with avatar_card:
            current_sign_label.set_text(f'CURRENT SIGN: {current_gloss}')
            avatar_display.set_content(generate_isl_avatar_svg(current_gloss, db_mode, state['speed']))
            _update_debug_info(current_gloss)

            queue_col.clear()
            with queue_col:
                for i, g in enumerate(gs):
                    color = 'text-slate-400' if i < idx else ('text-white font-bold' if i == idx else 'text-slate-500')
                    icon = '✓' if i < idx else ('▶' if i == idx else '○')
                    ui.label(f'{icon}  {g}').classes(f'{color} text-sm py-1')

        # Auto-advance queue step based on current sign duration and playback speed
        current_sign = current_gloss
        duration = ISL_SIGN_DEFINITIONS.get(current_sign, {}).get('duration', 1.5)
        dur = max(0.4, duration / state['speed'])
        state['current_idx'] += 1
 
        def _next():
            if state['is_playing']:
                _update_avatar()

        # Execute timer inside avatar_card context
        with avatar_card:
            ui.timer(dur, _next, once=True)

    def _update_debug_info(gloss: str):
        if not state['debug_mode']:
            debug_panel.classes('hidden')
            return
        debug_panel.classes(remove='hidden')
        info = ISL_SIGN_DEFINITIONS.get(gloss, {})
        val = validate_sign_metadata(info)

        debug_content.clear()
        with debug_content:
            ui.label(f"Asset: {info.get('asset', 'procedural.glb')} | Status: {info.get('validation_status', 'demo')}").classes("text-xs text-amber-400")
            ui.label(f"Zone: {val['signing_zone']} | Safety: {val['spatial_safety']}").classes("text-xs text-emerald-400")
            ui.label(f"Dominant: {val['dominant_hand']} | Two-handed: {val['two_handed']}").classes("text-xs text-slate-300")
            ui.label("Rig: 15-Bone Articulated Skeleton (5 Fingers/Hand)").classes("text-xs text-indigo-400 font-semibold")

    async def _on_audio_chunk(chunk: np.ndarray):
        """Callback from AudioRecorder on each chunk of microphone audio."""
        if not state['is_recording']:
            return

        with speech_section:
            level_bar.set_value(recorder.level)
        audio_buffer.append(chunk)

        segment = vad.process(chunk)
        if segment is not None and len(segment) > 0:
            svc = _get_services()
            if svc and svc.whisper and svc.whisper.is_loaded:
                res = svc.whisper.transcribe(segment)
                text = res.get('text', '').strip()
                if text:
                    await process_input(text)
            else:
                ui.notify('Whisper model loading... type text or use demo mode.', color='warning')

    async def toggle_recording():
        state['is_recording'] = not state['is_recording']
        svc = _get_services()

        with speech_section:
            if state['is_recording']:
                vad.reset()
                audio_buffer.clear()
                mic_btn.props('color=red icon=stop')
                mic_btn._text = 'STOP LISTENING'
                mic_btn.update()
                update_status('LISTENING')
                recording_indicator.classes(remove='hidden')
                await recorder.start(_on_audio_chunk)
            else:
                await recorder.stop()
                mic_btn.props('color=primary icon=mic')
                mic_btn._text = 'START LISTENING'
                mic_btn.update()
                update_status('PROCESSING')
                recording_indicator.classes('hidden')
                level_bar.set_value(0)

                if audio_buffer:
                    full_audio = np.concatenate(audio_buffer)
                    audio_buffer.clear()
                    if svc and svc.whisper and svc.whisper.is_loaded and len(full_audio) > 8000:
                        res = svc.whisper.transcribe(full_audio)
                        text = res.get('text', '').strip()
                        if text:
                            await process_input(text)

    def toggle_demo():
        state['demo_mode'] = not state['demo_mode']
        demo_btn.props(f'color={"warning" if state["demo_mode"] else "grey"}')
        if state['demo_mode']:
            demo_section.classes(remove='hidden')
            speech_section.classes('opacity-50 pointer-events-none')
            _load_demo_sentences()
        else:
            demo_section.classes('hidden')
            speech_section.classes(remove='opacity-50 pointer-events-none')

    def toggle_debug(e):
        state['debug_mode'] = e.value
        _update_avatar()

    def _load_demo_sentences():
        svc = _get_services()
        demo_list.clear()
        sentences = []
        if svc and svc.demo_manager:
            sentences = svc.demo_manager.get_sentences()
        if not sentences:
            sentences = [
                {'text': 'Hello, how are you?', 'language': 'en'},
                {'text': 'I want to go to school tomorrow.', 'language': 'en'},
                {'text': 'I need to visit the hospital.', 'language': 'en'},
                {'text': 'Mujhe college jaana hai.', 'language': 'hinglish'},
                {'text': 'Kal mujhe doctor se milna hai.', 'language': 'hinglish'},
                {'text': 'Mujhe tomorrow school jaana hai.', 'language': 'hinglish'},
            ]
        with demo_list:
            for s in sentences:
                txt = s.get('text', '')
                lang = s.get('language', 'en')
                with ui.card().classes('cursor-pointer hover:shadow-md transition-shadow glass-card p-3').on(
                    'click', lambda t=txt: asyncio.ensure_future(process_input(t))
                ):
                    ui.label(txt).classes('font-medium')
                    ui.badge(lang, color='info').classes('mt-1')

    def save_correction():
        svc = _get_services()
        corr = correction_input.value.strip()
        if corr and state['glosses'] and svc and svc.feedback_manager:
            original = ' '.join(state['glosses'])
            svc.feedback_manager.add_feedback(original, correct=False, correction=corr)
            ui.notify('Correction saved — thank you!', color='positive')
            correction_input.set_value('')

    # ── page layout ──
    with ui.column().classes('w-full max-w-[1600px] mx-auto q-pa-md gap-4'):

        # TOP BAR
        with ui.row().classes('w-full items-center justify-between glass-card p-3 flex-wrap gap-2'):
            with ui.row().classes('items-center gap-4'):
                domain_sel = ui.select(
                    ['General', 'Education', 'Healthcare', 'Emergency', 'Railway', 'Banking', 'Workplace', 'Government'],
                    value='General', label='Domain'
                ).classes('w-48')
                domain_sel.on('update:model-value', lambda e: state.update({'domain': e.args}))
                demo_btn = ui.button('Demo Mode', icon='science', on_click=toggle_demo).props('outline rounded color=grey')

            with ui.row().classes('items-center gap-2 flex-grow max-w-xl'):
                text_input = ui.input(placeholder='Type text to translate to ISL...').classes('flex-grow').props('outlined dense')
                ui.button('Translate', icon='send',
                          on_click=lambda: asyncio.ensure_future(process_input(text_input.value))
                          ).props('color=primary')

        # DEMO SECTION
        demo_section = ui.column().classes('w-full glass-card p-4 hidden')
        with demo_section:
            with ui.row().classes('items-center gap-2 mb-2'):
                ui.badge('DEMO MODE', color='warning')
                ui.label('Click a sentence to test the full pipeline').classes('font-semibold')
            demo_list = ui.row().classes('gap-3 flex-wrap')

        # 3‑COLUMN LAYOUT
        with ui.row().classes('w-full items-stretch gap-4 flex-wrap lg:flex-nowrap'):

            # ── SECTION A: SPEECH INPUT ──
            speech_section = ui.card().classes('glass-card p-4 min-w-[280px] flex-1 flex flex-col gap-4')
            with speech_section:
                ui.label('Speech Input').classes('text-lg font-bold border-b pb-2 w-full')
                mic_btn = ui.button('START LISTENING', icon='mic', on_click=lambda: asyncio.ensure_future(toggle_recording())).classes(
                    'w-full h-16 text-lg font-bold'
                ).props('color=primary rounded')

                with ui.row().classes('w-full justify-center gap-2'):
                    ui.button(icon='pause').props('flat round color=slate').on('click', lambda: recorder.pause())
                    ui.button(icon='clear').props('flat round color=slate').on(
                        'click', lambda: transcript_display.set_text('...')
                    )

                recording_indicator = ui.label('🔴 Listening...').classes('text-red-500 font-bold self-center hidden animate-pulse')
                level_bar = ui.linear_progress(value=0, show_value=False).props('color=blue size=10px rounded').classes('w-full')

                ui.label('Live Transcript:').classes('text-sm font-semibold mt-4 text-slate-500')
                transcript_card = ui.column().classes('w-full')
                with transcript_card:
                    transcript_display = ui.label('...').classes(
                        'w-full p-3 bg-slate-50 dark:bg-slate-900 rounded-md min-h-[100px] text-lg font-mono flex-grow'
                    )

            # ── SECTION B: TRANSLATION ──
            translation_card = ui.card().classes('glass-card p-4 min-w-[320px] flex-1 flex flex-col gap-4')
            with translation_card:
                ui.label('NLP & Translation').classes('text-lg font-bold border-b pb-2 w-full')

                with ui.row().classes('w-full items-center justify-between'):
                    ui.label('Detected Language:')
                    lang_badge = ui.badge('Waiting...', color='info')

                ui.label('Normalized Text:').classes('text-sm font-semibold mt-2 text-slate-500')
                normalized_display = ui.label('—').classes('w-full p-2 bg-slate-50 dark:bg-slate-900 rounded-md italic')

                ui.label('ISL Gloss Translation:').classes('text-sm font-semibold mt-2 text-slate-500')
                gloss_container = ui.row().classes(
                    'w-full p-3 bg-indigo-50 dark:bg-indigo-900/20 rounded-md gap-2 min-h-[60px] items-center flex-wrap'
                )
                with gloss_container:
                    ui.label('Waiting for input...').classes('text-slate-400')

                ui.label('Confidence Metrics:').classes('text-sm font-semibold mt-4 text-slate-500')
                with ui.column().classes('w-full gap-2 text-xs'):
                    for label_text in ['Speech', 'Language', 'Gloss', 'Match']:
                        with ui.row().classes('w-full items-center'):
                            ui.label(label_text).classes('w-20')
                            meter = ui.linear_progress(value=0).props('color=green').classes('flex-grow')
                            if label_text == 'Speech':
                                speech_meter = meter
                            elif label_text == 'Language':
                                lang_meter = meter
                            elif label_text == 'Gloss':
                                gloss_meter = meter
                            else:
                                match_meter = meter
                    with ui.row().classes('w-full items-center pt-2 border-t'):
                        ui.label('Overall').classes('w-20 font-bold')
                        overall_meter = ui.linear_progress(value=0).props('color=primary size=8px').classes('flex-grow')

            # ── SECTION C: ARTICULATED 3D ISL AVATAR ──
            avatar_card = ui.card().classes('glass-card p-4 min-w-[360px] flex-[1.5] flex flex-col gap-2')
            with avatar_card:
                with ui.row().classes('w-full justify-between items-center border-b pb-2 mb-1'):
                    ui.label('ISL Avatar Animation Engine').classes('text-lg font-bold')
                    ui.switch('Debug Mode', value=False, on_change=toggle_debug).props('dense text-xs color=amber')

                # Avatar display area
                with ui.element('div').classes(
                    'w-full relative bg-slate-950 rounded-xl overflow-hidden flex items-center justify-center p-2 border border-slate-800'
                ).style('min-height:380px'):
                    avatar_display = ui.html(generate_isl_avatar_svg('IDLE', False, state['speed'])).classes('w-full h-full')
                    ui.badge('REALISTIC ISL AVATAR', color='indigo').classes('absolute top-2 right-2')
                    current_sign_label = ui.label('CURRENT SIGN: (Idle)').classes(
                        'absolute bottom-3 left-3 text-white font-bold text-lg '
                        'bg-slate-900/80 px-3 py-1 rounded-md backdrop-blur-md border border-slate-700'
                    )

                # Skeleton / Joint Debug Overlay Panel
                debug_panel = ui.card().classes('w-full bg-slate-900 p-3 rounded-md text-xs font-mono border border-amber-500/40 hidden')
                with debug_panel:
                    ui.label('⚙️ SKELETON KINEMATIC RIG & TARGET DIAGNOSTICS').classes('font-bold text-amber-400 mb-1')
                    debug_content = ui.column().classes('gap-1')

                # Playback Controls
                with ui.row().classes('w-full justify-between items-center mt-2 bg-slate-50 dark:bg-slate-900 p-2 rounded-lg'):
                    with ui.row().classes('gap-1'):
                        ui.button(icon='play_arrow', on_click=lambda: (
                            state.update({'is_playing': True}), _update_avatar()
                        )).props('flat round color=primary')
                        ui.button(icon='pause', on_click=lambda: state.update({'is_playing': False})).props('flat round color=slate')
                        ui.button(icon='replay', on_click=lambda: (
                            state.update({'current_idx': 0, 'is_playing': True}), _update_avatar()
                        )).props('flat round color=slate')
                        ui.button(icon='stop', on_click=lambda: (
                            state.update({'is_playing': False}), avatar_display.set_content(generate_isl_avatar_svg('IDLE', state['debug_mode'], state['speed']))
                        )).props('flat round color=slate')
                    with ui.row().classes('items-center gap-2'):
                        ui.label('Speed:').classes('text-xs')
                        speed_slider = ui.slider(min=0.5, max=2.0, value=1.0, step=0.25).classes('w-28').props('label')
                        speed_slider.on('update:model-value', lambda e: (state.update({'speed': e.args}), _update_avatar()))

                # Animation Queue
                ui.label('Animation Queue').classes('text-sm font-semibold mt-2 text-slate-500')
                queue_col = ui.column().classes(
                    'w-full max-h-[150px] overflow-y-auto p-2 bg-slate-50 dark:bg-slate-900 rounded-md'
                )
                with queue_col:
                    ui.label('No signs in queue').classes('text-slate-400 text-sm')

        # ── FEEDBACK SECTION ──
        with ui.card().classes('glass-card w-full p-4 mt-2'):
            ui.label('Translation Feedback').classes('font-semibold mb-2')
            with ui.row().classes('items-center gap-4'):
                ui.label('Was this translation correct?')
                ui.button('👍 Yes', on_click=lambda: ui.notify('Thanks!', color='positive')).props('outline color=green')
                ui.button('👎 No', on_click=lambda: correction_row.classes(remove='hidden')).props('outline color=red')
            correction_row = ui.row().classes('items-center gap-2 mt-2 hidden')
            with correction_row:
                ui.label('Correct gloss:')
                correction_input = ui.input(placeholder='e.g. TOMORROW I GO SCHOOL').classes('flex-grow').props('outlined dense')
                ui.button('Save Correction', icon='save', on_click=save_correction).props('color=primary')
