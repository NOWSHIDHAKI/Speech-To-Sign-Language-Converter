from nicegui import ui
from app.ui.layout import create_layout


@ui.page('/privacy')
def privacy_page():
    create_layout('Privacy & Data')

    with ui.column().classes('w-full max-w-3xl mx-auto p-6'):
        with ui.row().classes('items-center gap-4 mb-8'):
            ui.icon('lock', size='4rem', color='primary')
            ui.label('PRIVACY & DATA').classes('text-3xl font-bold text-gray-800 dark:text-gray-100')

        with ui.card().classes('w-full p-6 mb-6'):
            ui.label('Offline Mode').classes('text-xl font-bold border-b pb-2 mb-4')
            with ui.row().classes('items-center gap-2 text-positive mb-2'):
                ui.icon('check_circle')
                ui.label('Your microphone audio stays on this device.')
            ui.markdown('''
            - **Speech recognition runs locally** using Faster-Whisper.
            - No audio is uploaded to any server or cloud API.
            - No transcript or translation data is uploaded anywhere.
            - Gesture assets and 3D models are stored locally on your machine.
            - Conversation history is saved directly to your local SQLite database.
            ''').classes('ml-4 text-lg')

        with ui.card().classes('w-full p-6 mb-6'):
            with ui.row().classes('items-center gap-2 border-b pb-2 mb-4'):
                ui.label('Data Storage').classes('text-xl font-bold')
                ui.icon('save', color='primary')
            ui.markdown('''
            **What is stored:**
            - Translation history (text and glosses)
            - Application settings
            - Personal vocabulary definitions
            - Feedback and corrections

            **Where:** Local SQLite database (`data/speech_to_isl.db`)

            **Audio Data:** Not stored by default. You can enable audio logging in Settings for debugging purposes.
            ''').classes('text-lg')

        with ui.card().classes('w-full p-6 mb-6'):
            with ui.row().classes('items-center gap-2 border-b pb-2 mb-4'):
                ui.label('Your Controls').classes('text-xl font-bold')
                ui.icon('tune', color='primary')
            ui.label('You have full control over your data.').classes('mb-4 text-lg')
            with ui.row().classes('gap-4'):
                ui.button('Review Settings', on_click=lambda: ui.navigate.to('/settings'), icon='settings').classes('bg-primary text-white')
                ui.button('Clear All Data', icon='delete_forever', color='negative',
                          on_click=lambda: ui.notify('Data clear requested', color='info')).classes('text-white')
