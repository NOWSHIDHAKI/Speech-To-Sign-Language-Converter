from nicegui import ui
from app.ui.layout import create_layout
from app.animation.isl_avatar import ISL_SIGN_DEFINITIONS, validate_sign_metadata


def _get_services():
    try:
        from app.services import services
        return services
    except Exception:
        return None


@ui.page('/dictionary')
def dictionary_page():
    create_layout('Gesture Dictionary')

    svc = _get_services()
    gestures_data = {}
    if svc and svc.dictionary:
        gestures_data = svc.dictionary.get_all()

    total_count = len(gestures_data)
    verified_count = sum(1 for v in gestures_data.values() if v.get('validation_status') == 'verified')
    demo_count = sum(1 for v in gestures_data.values() if v.get('validation_status') == 'demo')
    missing_count = sum(1 for v in gestures_data.values() if v.get('validation_status') in ['missing', 'unverified'])

    rows = []
    for idx, (gloss_key, info) in enumerate(gestures_data.items(), 1):
        g = info.get('gloss', gloss_key)
        defn = ISL_SIGN_DEFINITIONS.get(g, {})
        val = validate_sign_metadata(defn) if defn else {}

        rows.append({
            'id': idx,
            'gloss': g,
            'category': info.get('category', 'General').capitalize(),
            'status': info.get('validation_status', 'demo').capitalize(),
            'signing_zone': defn.get('signing_zone', 'CENTRAL_ZONE'),
            'dominant_hand': defn.get('dominant_hand', 'right').capitalize(),
            'finger_rig': '✓' if val.get('finger_rig_supported') else '✗',
            'hand_rig': '✓' if val.get('hand_rig_supported') else '✗',
            'duration': info.get('duration', 1.0),
            'description': info.get('description', 'No description available'),
        })

    if not rows:
        rows = [
            {'id': 1, 'gloss': 'HELLO', 'category': 'Greetings', 'status': 'Verified', 'signing_zone': 'HEAD_ZONE', 'dominant_hand': 'Right', 'finger_rig': '✓', 'hand_rig': '✓', 'duration': 1.2, 'description': 'Wave hand side to side'},
            {'id': 2, 'gloss': 'THANK_YOU', 'category': 'General', 'status': 'Demo', 'signing_zone': 'CENTRAL_ZONE', 'dominant_hand': 'Right', 'finger_rig': '✓', 'hand_rig': '✓', 'duration': 0.8, 'description': 'Hand from chin forward'},
        ]

    with ui.column().classes('w-full max-w-7xl mx-auto p-4'):
        ui.label('Gesture Dictionary & Anatomical Rig Status').classes('text-2xl font-bold mb-4')

        with ui.row().classes('w-full items-center justify-between mb-4 flex-wrap gap-2'):
            search_input = ui.input('Search Gloss').classes('w-64')

            with ui.row().classes('gap-2'):
                ui.select(['All', 'Greetings', 'Education', 'Healthcare', 'General'], value='All', label='Category').classes('w-36')
                ui.select(['All', 'Verified', 'Demo', 'Missing'], value='All', label='Status').classes('w-36')

            ui.button('+ ADD NEW GESTURE', on_click=lambda: add_dialog.open()).classes('bg-primary text-white')

        with ui.row().classes('w-full gap-4 mb-4 flex-wrap'):
            with ui.card().classes('flex-1 bg-slate-800 text-white p-4 min-w-[140px]'):
                ui.label(f'Total Gestures: {total_count}').classes('text-lg font-bold')
            with ui.card().classes('flex-1 bg-green-900 text-white p-4 min-w-[140px]'):
                ui.label(f'Verified: {verified_count}').classes('text-lg font-bold')
            with ui.card().classes('flex-1 bg-yellow-900 text-white p-4 min-w-[140px]'):
                ui.label(f'Demo: {demo_count}').classes('text-lg font-bold')
            with ui.card().classes('flex-1 bg-red-900 text-white p-4 min-w-[140px]'):
                ui.label(f'Missing: {missing_count}').classes('text-lg font-bold')

        columns = [
            {'name': 'gloss', 'label': 'Gloss', 'field': 'gloss', 'required': True, 'align': 'left'},
            {'name': 'category', 'label': 'Category', 'field': 'category', 'align': 'left'},
            {'name': 'status', 'label': 'Status', 'field': 'status', 'align': 'center'},
            {'name': 'signing_zone', 'label': 'Signing Zone', 'field': 'signing_zone', 'align': 'center'},
            {'name': 'dominant_hand', 'label': 'Dominant Hand', 'field': 'dominant_hand', 'align': 'center'},
            {'name': 'finger_rig', 'label': 'Finger Rig', 'field': 'finger_rig', 'align': 'center'},
            {'name': 'hand_rig', 'label': 'Hand Rig', 'field': 'hand_rig', 'align': 'center'},
            {'name': 'duration', 'label': 'Duration (s)', 'field': 'duration', 'align': 'right'},
            {'name': 'description', 'label': 'Description', 'field': 'description', 'align': 'left'},
        ]

        ui.table(columns=columns, rows=rows, row_key='id').classes('w-full')

    with ui.dialog() as add_dialog, ui.card().classes('w-full max-w-md p-4'):
        ui.label('Add New Gesture').classes('text-xl font-bold mb-2')
        ui.input('Gloss').classes('w-full')
        ui.input('Animation File').classes('w-full')
        ui.select(['ISL'], value='ISL', label='Language').classes('w-full')
        ui.input('Variant').classes('w-full')
        ui.textarea('Description').classes('w-full')
        ui.select(['Greetings', 'General', 'Healthcare', 'Education'], label='Category').classes('w-full')
        ui.select(['Verified', 'Demo', 'Unverified'], label='Validation Status').classes('w-full')
        ui.input('Reviewer / Source').classes('w-full')
        with ui.row().classes('w-full justify-end gap-2 mt-4'):
            ui.button('Save', on_click=lambda: add_dialog.close()).classes('bg-success text-white')
            ui.button('Cancel', on_click=lambda: add_dialog.close()).classes('bg-error text-white')
