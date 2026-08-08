from nicegui import ui
from app.ui.layout import create_layout


def _get_services():
    try:
        from app.services import services
        return services
    except Exception:
        return None


@ui.page('/vocabulary')
def vocabulary_page():
    create_layout('Personal Vocabulary')

    svc = _get_services()
    vocab_entries = []
    if svc and svc.repository:
        try:
            vocab_entries = svc.repository.get_vocabularies()
        except Exception:
            vocab_entries = []

    rows = []
    for v in vocab_entries:
        rows.append({
            'id': v.get('id', 1),
            'word': v.get('word', ''),
            'gloss': v.get('gloss', ''),
            'animation': v.get('preferred_animation', 'Standard'),
            'variant': v.get('preferred_variant', 'Standard'),
            'notes': v.get('notes', ''),
        })

    with ui.column().classes('w-full max-w-4xl mx-auto p-4'):
        ui.label('MY VOCABULARY').classes('text-2xl font-bold mb-4 text-primary')

        with ui.row().classes('w-full justify-between items-center mb-6 flex-wrap gap-2'):
            ui.input('Search Vocabulary...').props('prepend-icon=search').classes('w-64')
            ui.button('+ ADD WORD', on_click=lambda: add_dialog.open()).classes('bg-primary text-white')

        columns = [
            {'name': 'word', 'label': 'Word', 'field': 'word', 'align': 'left'},
            {'name': 'gloss', 'label': 'Gloss', 'field': 'gloss', 'align': 'left'},
            {'name': 'animation', 'label': 'Preferred Animation', 'field': 'animation', 'align': 'left'},
            {'name': 'variant', 'label': 'Variant', 'field': 'variant', 'align': 'center'},
            {'name': 'notes', 'label': 'Notes', 'field': 'notes', 'align': 'left'},
            {'name': 'actions', 'label': 'Actions', 'field': 'actions', 'align': 'center'},
        ]

        if not rows:
            with ui.card().classes('w-full p-8 items-center text-center glass-card'):
                ui.icon('favorite_border', size='3rem').classes('text-slate-400 mb-2')
                ui.label('No personal vocabulary yet. Add your first word!').classes('text-slate-500 italic text-lg')
        else:
            table = ui.table(columns=columns, rows=rows, row_key='id').classes('w-full')
            table.add_slot('body-cell-actions', '''
                <q-td :props="props">
                    <q-btn flat icon="edit" color="primary" @click="$parent.$emit('edit', props.row)" />
                    <q-btn flat icon="delete" color="negative" @click="$parent.$emit('delete', props.row)" />
                </q-td>
            ''')

    with ui.dialog() as add_dialog, ui.card().classes('w-full max-w-md p-4'):
        ui.label('Add Vocabulary Word').classes('text-xl font-bold mb-2')
        word_in = ui.input('Word').classes('w-full')
        gloss_in = ui.input('Gloss').classes('w-full')
        anim_in = ui.input('Preferred Animation').classes('w-full')
        variant_in = ui.input('Preferred Variant').classes('w-full')
        notes_in = ui.textarea('Notes').classes('w-full')

        def save_word():
            if svc and svc.repository and word_in.value:
                svc.repository.save_vocabulary(
                    word=word_in.value.strip(),
                    gloss=gloss_in.value.strip() or word_in.value.upper().strip(),
                    preferred_animation=anim_in.value.strip() or None,
                    variant=variant_in.value.strip() or None,
                    notes=notes_in.value.strip() or None,
                )
                ui.notify('Word added to vocabulary!', color='positive')
            add_dialog.close()

        with ui.row().classes('w-full justify-end gap-2 mt-4'):
            ui.button('Cancel', on_click=lambda: add_dialog.close(), color='gray')
            ui.button('Save', on_click=save_word, color='primary')
