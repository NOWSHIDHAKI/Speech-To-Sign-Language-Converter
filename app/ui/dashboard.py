"""Dashboard page — system overview with live data."""
from nicegui import ui
from .layout import create_layout


def _get_services():
    try:
        from app.services import services
        return services
    except Exception:
        return None


@ui.page('/')
def dashboard_page():
    """Main dashboard page of the application."""
    create_layout('Dashboard')

    svc = _get_services()

    # Real data from services
    dict_count = 0
    dict_verified = 0
    whisper_loaded = False
    whisper_model = 'Not loaded'
    transcript_count = 0
    avg_latency = '—'

    if svc:
        if svc.dictionary:
            all_signs = svc.dictionary.get_all()
            dict_count = len(all_signs)
            stats = svc.dictionary.get_stats()
            dict_verified = stats.get('verified', 0)
        if svc.whisper:
            whisper_loaded = svc.whisper.is_loaded
            whisper_model = svc.whisper.model_name or 'Not loaded'
        if svc.repository:
            try:
                transcript_count = len(svc.repository.get_transcripts(limit=9999))
            except Exception:
                pass
        if svc.metrics:
            lat = svc.metrics.get_current_latency()
            total = lat.get('total', 0)
            if total > 0:
                avg_latency = f'{total:.0f}ms'

    with ui.column().classes('w-full max-w-6xl mx-auto q-pa-md gap-6'):

        # Welcome Banner
        with ui.element('div').classes(
            'w-full p-8 rounded-xl text-white'
        ).style('background: linear-gradient(135deg, #6366f1 0%, #22d3ee 100%)'):
            ui.label('AI-Powered Speech to Indian Sign Language').classes('text-3xl font-bold')
            ui.label('Real-time, offline-first, context-aware speech-to-ISL translation').classes('text-lg mt-2 opacity-90')

        # System Status Cards
        ui.label('System Overview').classes('text-xl font-semibold text-slate-800 dark:text-slate-200')
        with ui.row().classes('w-full gap-4 flex-wrap'):

            with ui.card().classes('glass-card p-5 flex-1 min-w-[200px]'):
                with ui.row().classes('items-center w-full justify-between'):
                    ui.icon('mic', size='md').classes('text-blue-500')
                    ui.badge('LOADED' if whisper_loaded else 'OFFLINE',
                             color='green' if whisper_loaded else 'grey')
                ui.label('Speech Engine').classes('font-bold text-lg mt-2')
                ui.label(f'Model: {whisper_model}').classes('text-sm text-slate-500 dark:text-slate-400')

            with ui.card().classes('glass-card p-5 flex-1 min-w-[200px]'):
                with ui.row().classes('items-center w-full justify-between'):
                    ui.icon('menu_book', size='md').classes('text-purple-500')
                    ui.badge('ACTIVE', color='green')
                ui.label('ISL Dictionary').classes('font-bold text-lg mt-2')
                ui.label(f'{dict_count} signs ({dict_verified} verified)').classes('text-sm text-slate-500 dark:text-slate-400')

            with ui.card().classes('glass-card p-5 flex-1 min-w-[200px]'):
                with ui.row().classes('items-center w-full justify-between'):
                    ui.icon('storage', size='md').classes('text-orange-500')
                    ui.badge('READY', color='green')
                ui.label('Local Database').classes('font-bold text-lg mt-2')
                ui.label(f'Records: {transcript_count}').classes('text-sm text-slate-500 dark:text-slate-400')

            with ui.card().classes('glass-card p-5 flex-1 min-w-[200px]'):
                with ui.row().classes('items-center w-full justify-between'):
                    ui.icon('speed', size='md').classes('text-green-500')
                    ui.badge(avg_latency, color='blue')
                ui.label('Performance').classes('font-bold text-lg mt-2')
                ui.label('Avg pipeline latency').classes('text-sm text-slate-500 dark:text-slate-400')

        # Quick Actions
        ui.label('Quick Actions').classes('text-xl font-semibold mt-2 text-slate-800 dark:text-slate-200')
        with ui.row().classes('w-full gap-4 flex-wrap'):
            ui.button('🎤 Start Translating', on_click=lambda: ui.navigate.to('/translator')).classes(
                'h-14 text-md font-semibold flex-1 min-w-[160px]'
            ).props('color=primary outline')
            ui.button('📖 Browse Dictionary', on_click=lambda: ui.navigate.to('/dictionary')).classes(
                'h-14 text-md font-semibold flex-1 min-w-[160px]'
            ).props('color=secondary outline')
            ui.button('📚 Learn ISL', on_click=lambda: ui.navigate.to('/learning')).classes(
                'h-14 text-md font-semibold flex-1 min-w-[160px]'
            ).props('outline')
            ui.button('🎮 Try Demo', on_click=lambda: ui.navigate.to('/translator?demo=true')).classes(
                'h-14 text-md font-semibold flex-1 min-w-[160px]'
            ).props('color=info outline')

        # Pipeline Diagram
        ui.label('Processing Pipeline').classes('text-xl font-semibold mt-2 text-slate-800 dark:text-slate-200')
        with ui.card().classes('glass-card w-full p-6'):
            with ui.row().classes('w-full items-center justify-around text-center flex-wrap gap-4'):
                stages = [
                    ('Audio Input', 'mic'),
                    ('Speech-to-Text', 'record_voice_over'),
                    ('NLP Processing', 'psychology'),
                    ('Gloss Conversion', 'translate'),
                    ('Sign Animation', 'accessibility_new'),
                ]
                for i, (name, icon) in enumerate(stages):
                    with ui.column().classes('items-center'):
                        ui.icon(icon, size='lg').classes('text-primary mb-2')
                        ui.label(name).classes('text-sm font-semibold')
                        ui.badge('READY', color='green').classes('mt-1')
                    if i < len(stages) - 1:
                        ui.icon('arrow_forward', size='sm').classes('text-slate-400 hidden md:block')
