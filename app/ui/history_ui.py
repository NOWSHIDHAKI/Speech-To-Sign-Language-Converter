from nicegui import ui
import json
from app.ui.layout import create_layout


def _get_services():
    try:
        from app.services import services
        return services
    except Exception:
        return None


@ui.page('/history')
def history_page():
    create_layout('Translation History')

    svc = _get_services()
    transcripts = []
    if svc and svc.repository:
        try:
            transcripts = svc.repository.get_transcripts(limit=100)
        except Exception:
            transcripts = []

    rows = []
    for idx, t in enumerate(transcripts, 1):
        gloss_raw = t.get('gloss', '[]')
        try:
            gloss_list = json.loads(gloss_raw) if isinstance(gloss_raw, str) else gloss_raw
            gloss_str = ' '.join(gloss_list) if isinstance(gloss_list, list) else str(gloss_list)
        except Exception:
            gloss_str = str(gloss_raw)

        ts = str(t.get('timestamp', ''))[:16].replace('T', ' ')
        rows.append({
            'id': t.get('id', idx),
            'time': ts or 'Just now',
            'text': t.get('speech_text', ''),
            'lang': t.get('detected_language', 'en').upper(),
            'gloss': gloss_str,
            'conf': f"{t.get('confidence', 0.9):.2f}",
            'domain': t.get('domain', 'general').capitalize(),
            'latency': f"{t.get('latency_ms', 0):.0f}ms",
        })

    total_translations = len(rows)

    with ui.column().classes('w-full max-w-6xl mx-auto p-4'):
        with ui.row().classes('w-full justify-between items-center mb-6 flex-wrap gap-2'):
            ui.label('Translation History').classes('text-2xl font-bold')
            with ui.row().classes('gap-4'):
                ui.label(f'Total Translations: {total_translations}').classes('text-slate-500 font-semibold')

        with ui.row().classes('w-full justify-between mb-4 flex-wrap gap-2'):
            with ui.row().classes('gap-2'):
                ui.input('Search transcript...').classes('w-48')
                ui.select(['All', 'ENGLISH', 'HINGLISH', 'HINDI'], value='All', label='Language').classes('w-36')
                ui.select(['All', 'General', 'Healthcare', 'Education'], value='All', label='Domain').classes('w-36')

            with ui.row().classes('gap-2'):
                ui.button('Export JSON', icon='download',
                          on_click=lambda: ui.notify('History exported', color='positive')).classes('bg-primary text-white')
                ui.button('Clear History', icon='delete', color='negative',
                          on_click=lambda: _clear_history(svc)).classes('text-white')

        columns = [
            {'name': 'time', 'label': 'Time', 'field': 'time', 'align': 'left'},
            {'name': 'text', 'label': 'Speech Text', 'field': 'text', 'align': 'left'},
            {'name': 'lang', 'label': 'Language', 'field': 'lang', 'align': 'center'},
            {'name': 'gloss', 'label': 'Gloss', 'field': 'gloss', 'align': 'left'},
            {'name': 'conf', 'label': 'Confidence', 'field': 'conf', 'align': 'right'},
            {'name': 'domain', 'label': 'Domain', 'field': 'domain', 'align': 'center'},
            {'name': 'latency', 'label': 'Latency', 'field': 'latency', 'align': 'right'},
        ]

        if not rows:
            with ui.card().classes('w-full p-8 items-center text-center glass-card'):
                ui.icon('history', size='3rem').classes('text-slate-400 mb-2')
                ui.label('No translation history yet. Try translating some speech or text!').classes('text-slate-500 italic text-lg')
        else:
            ui.table(columns=columns, rows=rows, row_key='id').classes('w-full')


def _clear_history(svc):
    if svc and svc.repository:
        try:
            svc.repository.clear_history()
            ui.notify('History cleared', color='positive')
        except Exception:
            pass
