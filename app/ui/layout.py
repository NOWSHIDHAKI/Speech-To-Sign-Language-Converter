from nicegui import ui
from typing import Optional, Dict

class StatusManager:
    """Manages the global system status for the UI."""
    _instance = None
    
    STATUS_MAP = {
        'READY': {'icon': 'check_circle', 'color': 'text-green-500', 'text': 'System Ready'},
        'LISTENING': {'icon': 'mic', 'color': 'text-blue-500', 'text': 'Listening...'},
        'PROCESSING': {'icon': 'sync', 'color': 'text-yellow-500', 'text': 'Processing...'},
        'TRANSLATING': {'icon': 'g_translate', 'color': 'text-purple-500', 'text': 'Translating...'},
        'SIGNING': {'icon': 'sign_language', 'color': 'text-indigo-500', 'text': 'Signing...'},
        'OFFLINE': {'icon': 'lock', 'color': 'text-gray-500', 'text': 'Offline Mode'},
        'ERROR': {'icon': 'error', 'color': 'text-red-500', 'text': 'Error'},
    }
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StatusManager, cls).__new__(cls)
            cls._instance.current_status = 'READY'
            cls._instance.callbacks = []
        return cls._instance
        
    def set_status(self, status: str):
        """Update the system status and notify callbacks."""
        if status in self.STATUS_MAP:
            self.current_status = status
            for callback in self.callbacks:
                callback(self.STATUS_MAP[status])
                
    def register_callback(self, callback):
        """Register a callback for status updates."""
        self.callbacks.append(callback)
        callback(self.STATUS_MAP[self.current_status])
        
    def get_current(self) -> Dict[str, str]:
        return self.STATUS_MAP[self.current_status]


def update_status(status: str):
    """Global helper to update system status."""
    StatusManager().set_status(status)


def add_custom_css():
    """Inject custom CSS for the application styling."""
    ui.add_head_html('''
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            :root {
                --primary: #6366f1;
                --accent: #22d3ee;
                --success: #22c55e;
                --warning: #f59e0b;
                --error: #ef4444;
                --info: #3b82f6;
            }
            
            /* Light Mode */
            body {
                font-family: 'Inter', sans-serif;
                background-color: #f8fafc;
                color: #0f172a;
                transition: background-color 0.3s, color 0.3s;
            }
            .glass-card {
                background: #ffffff;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                border-radius: 12px;
                border: 1px solid rgba(0,0,0,0.05);
            }
            
            /* Dark Mode */
            body.body--dark {
                background-color: #0f172a;
                color: #f8fafc;
            }
            body.body--dark .glass-card {
                background: #1e293b;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
                border: 1px solid rgba(255,255,255,0.05);
            }
            
            /* Custom Scrollbar */
            ::-webkit-scrollbar { width: 8px; height: 8px; }
            ::-webkit-scrollbar-track { background: transparent; }
            ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
            body.body--dark ::-webkit-scrollbar-thumb { background: #475569; }
            
            /* Utils */
            .nav-active {
                background-color: rgba(99, 102, 241, 0.1);
                color: var(--primary) !important;
                border-right: 3px solid var(--primary);
                font-weight: 600;
            }
            
            /* Animations */
            @keyframes pulse-ring {
                0% { transform: scale(0.8); box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.7); }
                70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(99, 102, 241, 0); }
                100% { transform: scale(0.8); box-shadow: 0 0 0 0 rgba(99, 102, 241, 0); }
            }
            .status-indicator {
                animation: pulse-ring 2s infinite;
            }
            
            @media (prefers-reduced-motion: reduce) {
                * { animation: none !important; transition: none !important; }
            }
        </style>
    ''')

def create_layout(title: str = ''):
    """Creates the shared application layout."""
    add_custom_css()
    
    # Force dark mode state handling
    dark = ui.dark_mode()
    
    with ui.header().classes('items-center justify-between q-pa-sm').style('background: var(--primary); color: white;'):
        # Left: Logo and Title
        with ui.row().classes('items-center no-wrap cursor-pointer'):
            ui.icon('sign_language').classes('text-2xl')
            ui.label('AI-POWERED SPEECH TO ISL').classes('text-lg font-bold hidden sm:block ml-2')
            
        # Center: Subtitle
        ui.label('Real-time • Offline • Accessible').classes('text-sm opacity-80 hidden md:block')
        
        # Right: Status and Controls
        with ui.row().classes('items-center gap-4'):
            # Offline Badge
            with ui.row().classes('items-center gap-1 bg-white/20 px-2 py-1 rounded-md text-xs font-semibold'):
                ui.icon('lock', size='xs')
                ui.label('OFFLINE')
                
            # Dynamic Status Badge
            status_row = ui.row().classes('items-center gap-1 bg-white/20 px-2 py-1 rounded-md text-xs font-semibold')
            status_icon = ui.icon('check_circle', size='xs').classes('status-indicator')
            status_text = ui.label('READY')
            
            def update_ui_status(status_data):
                status_icon.name = status_data['icon']
                status_text.text = status_data['text']
                
            StatusManager().register_callback(update_ui_status)
            
            # Dark Mode Toggle
            ui.button(icon='dark_mode' if not dark.value else 'light_mode', 
                      on_click=lambda: dark.toggle()).props('flat round color=white size=sm')

    # Left Drawer Navigation
    with ui.left_drawer(value=True, fixed=True).classes('bg-slate-50 dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800') as drawer:
        nav_items = [
            ('Dashboard', '/', 'dashboard'),
            ('Translator', '/translator', 'sync_alt'),
            ('Dictionary', '/dictionary', 'menu_book'),
            ('My Vocabulary', '/vocabulary', 'favorite'),
            ('History', '/history', 'history'),
            ('Learn ISL', '/learning', 'school'),
            ('Evaluation', '/evaluation', 'analytics'),
            ('Settings', '/settings', 'settings'),
            ('Privacy', '/privacy', 'security'),
            ('About', '/about', 'info')
        ]
        
        with ui.column().classes('w-full mt-4 gap-1 px-2'):
            for label, route, icon in nav_items:
                # Basic active state highlighting logic
                is_active = False # Ideally handled dynamically based on router
                btn = ui.button(label, icon=icon).classes(f'w-full justify-start {"nav-active" if is_active else "text-slate-600 dark:text-slate-400"}').props('flat align=left')
                # Add basic navigation
                btn.on('click', lambda r=route: ui.navigate.to(r))

    # Mobile menu toggle
    with ui.page_sticky(position='bottom-right', x_offset=20, y_offset=20).classes('sm:hidden'):
        ui.button(icon='menu', on_click=drawer.toggle).props('fab color=primary')

    # Footer
    with ui.footer().classes('bg-transparent text-slate-500 text-xs flex justify-between p-2 border-t border-slate-200 dark:border-slate-800'):
        ui.label('Speech to ISL v1.0.0')
        ui.label('© 2026')
