from nicegui import ui
from app.ui.layout import create_layout
from app.config import settings

@ui.page('/settings')
def settings_page():
    create_layout('Settings')
    
    def save_settings():
        ui.notify('Settings saved successfully!', color='positive')
        
    with ui.column().classes('w-full max-w-4xl mx-auto p-4'):
        ui.label('Settings').classes('text-2xl font-bold mb-6')
        
        with ui.card().classes('w-full p-4 mb-4'):
            ui.label('Speech Recognition').classes('text-lg font-semibold border-b pb-2 mb-4')
            with ui.row().classes('items-center gap-4'):
                ui.select(['Tiny', 'Base', 'Small'], value='Base', label='Whisper Model').classes('w-48')
                ui.select(['Auto', 'English', 'Hindi', 'Telugu'], value='Auto', label='Language').classes('w-48')
            ui.label('* Changing the model requires a reload of the recognition engine.').classes('text-xs text-gray-500 mt-2')

        with ui.card().classes('w-full p-4 mb-4'):
            ui.label('Sign Language & Animation').classes('text-lg font-semibold border-b pb-2 mb-4')
            ui.select(['Indian Sign Language (ISL)'], value='Indian Sign Language (ISL)', label='Sign Language').classes('w-64').disable()
            with ui.row().classes('items-center gap-4 mt-4'):
                ui.label('Animation Speed:')
                speed_slider = ui.slider(min=0.5, max=2.0, step=0.1, value=1.0).classes('w-48')
                ui.label().bind_text_from(speed_slider, 'value', backward=lambda v: f'{v}x')
            ui.switch('Auto Play Animations', value=True).classes('mt-2')

        with ui.card().classes('w-full p-4 mb-4'):
            ui.label('Context & Personalization').classes('text-lg font-semibold border-b pb-2 mb-4')
            ui.switch('Enable Context-Aware Translation', value=True)
            ui.number('Context Length (sentences)', value=3, min=1, max=20).classes('w-48 mt-2')
            ui.switch('Enable Personal Vocabulary', value=True).classes('mt-2')
            ui.select(['General', 'Healthcare', 'Education'], value='General', label='Default Domain').classes('w-48 mt-4')

        with ui.card().classes('w-full p-4 mb-4'):
            ui.label('Privacy & Storage').classes('text-lg font-semibold border-b pb-2 mb-4')
            ui.switch('Offline Mode (Always On)', value=True).disable()
            ui.switch('Save Translation History', value=True)
            ui.switch('Save Audio Recordings', value=False).classes('text-warning')
            ui.label('Warning: Saving audio consumes significant disk space.').classes('text-xs text-warning ml-8')

        with ui.row().classes('w-full justify-end gap-4 mt-4'):
            ui.button('Reset to Defaults', color='negative').props('outline')
            ui.button('Save Settings', on_click=save_settings, color='primary').classes('text-white')
