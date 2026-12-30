# utils/translations.py

TRANSLATIONS = {
    'it': {
        'welcome_title': '🎨 *Benvenuto nel Color Palette Bot!*',
        'welcome_body': 'Inviami una foto e io ti estrarrò una palette di colori dominanti.\n\n',
        'settings_current': '*Impostazioni attuali:*\n• Colori estratti: {num_colors}\n\n',
        'menu_send_photo': '🎨 Invia una foto',
        'menu_num_colors': '⚙️ Numero colori',
        'menu_accessibility': '♿ Accessibilità',
        'menu_harmony': '🎯 Armonia',
        'menu_export_figma': '📤 Export Figma',
        'menu_css': '🎨 CSS',
        'menu_help': '📖 Guida',
        'menu_info': 'ℹ️ Info',
        'menu_back': '↩️ Torna al menu',
        'language_title': '🌐 Seleziona la lingua',
        'language_changed': '✅ Lingua impostata su: {lang_name}',
        'no_palette': '❌ Nessuna palette trovata. Invia prima una foto!',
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