from nicegui import ui
from app.ui.layout import create_layout


def _get_services():
    try:
        from app.services import services
        return services
    except Exception:
        return None


@ui.page('/learning')
def learning_page():
    create_layout('Learn ISL')

    svc = _get_services()
    gestures_data = {}
    if svc and svc.dictionary:
        gestures_data = svc.dictionary.get_all()

    cards_list = []
    for gloss_key, info in gestures_data.items():
        cards_list.append((
            info.get('gloss', gloss_key),
            info.get('category', 'General').capitalize(),
            info.get('validation_status', 'demo').capitalize(),
            info.get('description', 'Sign gesture')
        ))

    if not cards_list:
        cards_list = [
            ('HELLO', 'Greetings', 'Verified', 'Wave hand side to side'),
            ('THANK_YOU', 'General', 'Demo', 'Hand from chin forward'),
            ('DOCTOR', 'Healthcare', 'Demo', 'Point to wrist/pulse'),
            ('STUDENT', 'Education', 'Verified', 'Open hand reading motion'),
            ('SCHOOL', 'Education', 'Verified', 'Clap palms twice'),
            ('HOSPITAL', 'Healthcare', 'Demo', 'Cross sign on shoulder'),
        ]

    with ui.column().classes('w-full max-w-5xl mx-auto p-4'):
        ui.label('LEARN ISL').classes('text-3xl font-bold text-primary mb-2')
        ui.label('Explore and learn Indian Sign Language vocabulary interactively.').classes('text-slate-500 mb-6')

        with ui.row().classes('w-full justify-between items-center mb-6 flex-wrap gap-2'):
            ui.input('Search specific signs...').props('prepend-icon=search').classes('w-64')
            with ui.row().classes('gap-2 flex-wrap'):
                for cat in ['All', 'Greetings', 'Education', 'Healthcare', 'General']:
                    ui.button(cat).props('outline').classes('rounded-full')

        with ui.row().classes('w-full gap-4 flex-wrap'):
            for sign, cat, status, desc in cards_list:
                with ui.card().classes('glass-card w-64 flex flex-col items-start p-4 cursor-pointer hover:shadow-lg transition-shadow').on(
                    'click', lambda s=sign: ui.navigate.to(f'/translator?sign={s}')
                ):
                    ui.label(sign).classes('text-xl font-bold mb-1 text-indigo-600 dark:text-indigo-400')
                    ui.label(desc).classes('text-xs text-slate-500 mb-3 line-clamp-2')
                    with ui.row().classes('gap-2 mb-4 w-full justify-between items-center'):
                        ui.badge(cat, color='info')
                        ui.badge(status, color='positive' if status == 'Verified' else 'warning')
                    ui.button('Learn Sign', icon='school', color='secondary').classes('w-full mt-auto text-white')

        ui.separator().classes('my-8')

        with ui.card().classes('glass-card w-full p-6 opacity-80'):
            with ui.row().classes('items-center gap-4'):
                ui.icon('videocam', size='3rem', color='gray')
                with ui.column():
                    ui.label('SIGN → SPEECH').classes('text-xl font-bold')
                    ui.label('Coming in Version 2').classes('text-sm text-primary font-semibold uppercase')
                    ui.label('Pipeline: Camera → ISL Recognition → Text → Speech').classes('text-slate-500')
