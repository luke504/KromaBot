# utils/translations.py

TRANSLATIONS = {
    'it': {
        'welcome_commands': '*Comandi disponibili:*\n/start - Messaggio di benvenuto\n/help - Guida all\'uso\n/colors <numero> - Imposta il numero di colori ({min_colors}-{max_colors})\n\n*Esempio:* `/colors 5` per 5 colori',
        'help_text': '📖 *Come usare il bot:*\n\n1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n2. *Personalizza* - Usa `/colors <numero>` o il menu per cambiare il numero di colori\n   (da {min_colors} a {max_colors})\n3. *Formati supportati* - JPEG, PNG, WebP\n\nIl bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi.',
        'colors_set_success': '✅ Numero di colori impostato a: {num_colors}',
        'colors_out_of_range': '❌ Inserisci un numero tra {min_colors} e {max_colors}',
        'colors_invalid_number': '❌ Inserisci un numero valido tra {min_colors} e {max_colors}',
        'colors_menu_title': '🎨 *Imposta numero di colori*\n\nSeleziona quanti colori vuoi estrarre dalle immagini:\n*Range:* {min_colors} - {max_colors} colori\n*Attuale:* {current_colors} colori\n\nUsa i pulsanti qui sotto per impostare. Il segno ✅ indica l\'impostazione attuale.',
        'colors_menu_title_updated': '✅ *Numero di colori impostato a: {num_colors}*\n\nSeleziona quanti colori vuoi estrarre dalle immagini:\n*Range:* {min_colors} - {max_colors} colori\n*Attuale:* {num_colors} colori\n\nUsa i pulsanti qui sotto per cambiare. Il segno ✅ indica l\'impostazione attuale.',
        'colors_button': '{emoji}{num} colori',
        'colors_invalid_alert': '❌ Numero non valido. Deve essere tra {min_colors} e {max_colors}',
        'no_palette_with_menu': '❌ Nessuna palette trovata. Invia prima una foto!',
        'no_palette_simple': '❌ Nessuna palette trovata. Invia prima una foto con /start!',
        'accessibility_title': '♿ *Analisi Accessibilità WCAG*',
        'harmony_title': '🎯 *Analisi Armonia Cromatica*',
        'figma_caption': '🎨 Design Tokens per Figma!\n\nImporta questo file in Figma:\nPlugins → Tokens Studio for Figma → Load',
        'figma_caption_short': '🎨 Design Tokens per Figma!',
        'css_title': '🎨 *Variabili CSS generate*',
        'css_duplicates_removed': '✅ Rimossi {count} colori duplicati',
        'css_duplicates_present': '⚠️ {count} colori duplicati presenti',
        'css_note_hue': '🎯 Naming per tonalità',
        'css_note_seq': '🔢 Naming sequenziale',
        'css_note_no_dedupe': '⚠️ Deduplicazione disattivata',
        'css_unknown_arg': '❓ Argomento non riconosciuto: `{arg}`\n\n*Formati disponibili:* json, scss, less, tailwind\n*Flags disponibili:* `--hue`, `--seq`, `--no-dedupe`\n\n*Esempi:*\n`/css json --hue`\n`/css tailwind --no-dedupe`',
        'css_too_few_colors': '⚠️ Palette con solo {count} colori.\nServono almeno 3 colori per generare CSS.\n\nInvia un\'altra foto o aumenta il numero con /colors.',
        'photo_extract_error': '❌ Non è stato possibile estrarre colori dall\'immagine.',
        'photo_processing_error': '❌ Si è verificato un errore durante l\'elaborazione dell\'immagine. Riprova con un\'immagine diversa.',
        'photo_palette_title': '🎨 *Palette di colori {type_colors} estratta:*',
        'photo_color_line': '{index}. **{name}**\n   • HEX: `{hex}`\n   • RGB: `{rgb}`\n\n',
        'photo_configure_hint': '_Configura con_ `/colors <{min_colors}-{max_colors}>`',
        'photo_type_complementary': 'complementari',
        'photo_type_empty': '',
        'error_generic': '❌ Si è verificato un errore imprevisto. Riprova più tardi.',
        'upload_photo_text': '📸 *Inviami una foto per estrarre i colori*\n\nPuoi inviare una foto ora o tornare al menu.',
        'info_text': 'ℹ️ *Informazioni sul bot*\n\nQuesto bot estrae palette di colori da immagini usando algoritmi avanzati.\n\nSviluppato con ❤️ per designer e creativi.',
    },
    'en': {
        'welcome_title': '🎨 *Welcome to Color Palette Bot!*',
        'welcome_body': 'Send me a photo and I will extract a dominant color palette.\n\n',
        'settings_current': '*Current settings:*\n• Extracted colors: {num_colors}\n\n',
        'menu_send_photo': '🎨 Send a photo',
        'menu_num_colors': '⚙️ Number of colors',
        'menu_accessibility': '♿ Accessibility',
        'menu_harmony': '🎯 Harmony',
        'menu_export_figma': '📤 Export Figma',
        'menu_css': '🎨 CSS',
        'menu_help': '📖 Guide',
        'menu_info': 'ℹ️ Info',
        'menu_back': '↩️ Back to menu',
        'language_title': '🌐 Select language',
        'language_changed': '✅ Language set to: {lang_name}',
        'no_palette': '❌ No palette found. Send a photo first!',
    },
    'es': {
        'welcome_title': '🎨 *¡Bienvenido al Color Palette Bot!*',
        'welcome_body': 'Envíame una foto y extraeré una paleta de colores dominantes.\n\n',
        'settings_current': '*Configuración actual:*\n• Colores extraídos: {num_colors}\n\n',
        'menu_send_photo': '🎨 Enviar una foto',
        'menu_num_colors': '⚙️ Número de colores',
        'menu_accessibility': '♿ Accesibilidad',
        'menu_harmony': '🎯 Armonía',
        'menu_export_figma': '📤 Exportar Figma',
        'menu_css': '🎨 CSS',
        'menu_help': '📖 Guía',
        'menu_info': 'ℹ️ Información',
        'menu_back': '↩️ Volver al menú',
        'language_title': '🌐 Selecciona el idioma',
        'language_changed': '✅ Idioma establecido en: {lang_name}',
        'no_palette': '❌ No se encontró ninguna paleta. ¡Envía primero una foto!',
    },
}

LANGUAGE_NAMES = {
    'it': 'Italiano 🇮🇹',
    'en': 'English 🇬🇧',
    'es': 'Español 🇪🇸',
}

DEFAULT_LANG = 'it'


def t(key: str, lang: str = DEFAULT_LANG, **kwargs) -> str:
    """Restituisce la stringa tradotta per la chiave e lingua richieste."""
    strings = TRANSLATIONS.get(lang, TRANSLATIONS[DEFAULT_LANG])
    text = strings.get(key, strings.get(key, key))  # fallback alla chiave stessa
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return text