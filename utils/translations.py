# utils/translations.py

TRANSLATIONS = {
    'it': {
        # --- Benvenuto / menu ---
        'welcome_title': '🎨 *Benvenuto nel Color Palette Bot!*',
        'welcome_body': 'Inviami una foto e io ti estrarrò una palette di colori dominanti.\n\n',
        'settings_current': '*Impostazioni attuali:*\n• Colori estratti: {num_colors}\n\n',
        'welcome_commands': '*Comandi disponibili:*\n/start - Messaggio di benvenuto\n/help - Guida all\'uso\n/colors <numero> - Imposta il numero di colori ({min_colors}-{max_colors})\n\n*Esempio:* `/colors 5` per 5 colori',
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
        'error_generic': '❌ Si è verificato un errore imprevisto. Riprova più tardi.',
        'upload_photo_text': '📸 *Inviami una foto per estrarre i colori*\n\nPuoi inviare una foto ora o tornare al menu.',
        'info_text': 'ℹ️ *Informazioni sul bot*\n\nQuesto bot estrae palette di colori da immagini usando algoritmi avanzati.\n\nSviluppato con ❤️ per designer e creativi.',

        # --- Help ---
        'help_text': '📖 *Come usare il bot:*\n\n1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n2. *Personalizza* - Usa `/colors <numero>` o il menu per cambiare il numero di colori\n   (da {min_colors} a {max_colors})\n3. *Formati supportati* - JPEG, PNG, WebP\n\nIl bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi.',

        # --- Colori ---
        'colors_set_success': '✅ Numero di colori impostato a: {num_colors}',
        'colors_out_of_range': '❌ Inserisci un numero tra {min_colors} e {max_colors}',
        'colors_invalid_number': '❌ Inserisci un numero valido tra {min_colors} e {max_colors}',
        'colors_menu_title': '🎨 *Imposta numero di colori*\n\nSeleziona quanti colori vuoi estrarre dalle immagini:\n*Range:* {min_colors} - {max_colors} colori\n*Attuale:* {current_colors} colori\n\nUsa i pulsanti qui sotto per impostare. Il segno ✅ indica l\'impostazione attuale.',
        'colors_menu_title_updated': '✅ *Numero di colori impostato a: {num_colors}*\n\nSeleziona quanti colori vuoi estrarre dalle immagini:\n*Range:* {min_colors} - {max_colors} colori\n*Attuale:* {num_colors} colori\n\nUsa i pulsanti qui sotto per cambiare. Il segno ✅ indica l\'impostazione attuale.',
        'colors_button': '{emoji}{num} colori',
        'colors_invalid_alert': '❌ Numero non valido. Deve essere tra {min_colors} e {max_colors}',

        # --- Accessibilità / Armonia / Figma ---
        'accessibility_title': '♿ *Analisi Accessibilità WCAG*',
        'harmony_title': '🎯 *Analisi Armonia Cromatica*',
        'figma_caption': '🎨 Design Tokens per Figma!\n\nImporta questo file in Figma:\nPlugins → Tokens Studio for Figma → Load',
        'figma_caption_short': '🎨 Design Tokens per Figma!',

        # --- CSS ---
        'css_title': '🎨 *Variabili CSS generate*',
        'css_duplicates_removed': '✅ Rimossi {count} colori duplicati',
        'css_duplicates_present': '⚠️ {count} colori duplicati presenti',
        'css_note_hue': '🎯 Naming per tonalità',
        'css_note_seq': '🔢 Naming sequenziale',
        'css_note_no_dedupe': '⚠️ Deduplicazione disattivata',
        'css_unknown_arg': '❓ Argomento non riconosciuto: `{arg}`\n\n*Formati disponibili:* json, scss, less, tailwind\n*Flags disponibili:* `--hue`, `--seq`, `--no-dedupe`\n\n*Esempi:*\n`/css json --hue`\n`/css tailwind --no-dedupe`',
        'css_too_few_colors': '⚠️ Palette con solo {count} colori.\nServono almeno 3 colori per generare CSS.\n\nInvia un\'altra foto o aumenta il numero con /colors.',

        # --- Foto ---
        'photo_extract_error': '❌ Non è stato possibile estrarre colori dall\'immagine.',
        'photo_processing_error': '❌ Si è verificato un errore durante l\'elaborazione dell\'immagine. Riprova con un\'immagine diversa.',
        'photo_palette_title': '🎨 *Palette di colori {type_colors} estratta:*',
        'photo_color_line': '{index}. **{name}**\n   • HEX: `{hex}`\n   • RGB: `{rgb}`\n\n',
        'photo_configure_hint': '_Configura con_ `/colors <{min_colors}-{max_colors}>`',
        'photo_type_complementary': 'complementari',
        'photo_type_empty': '',
    },

    'en': {
        # --- Welcome / menu ---
        'welcome_title': '🎨 *Welcome to Color Palette Bot!*',
        'welcome_body': 'Send me a photo and I will extract a dominant color palette.\n\n',
        'settings_current': '*Current settings:*\n• Extracted colors: {num_colors}\n\n',
        'welcome_commands': '*Available commands:*\n/start - Welcome message\n/help - Usage guide\n/colors <number> - Set the number of colors ({min_colors}-{max_colors})\n\n*Example:* `/colors 5` for 5 colors',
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
        'error_generic': '❌ An unexpected error occurred. Please try again later.',
        'upload_photo_text': '📸 *Send me a photo to extract colors*\n\nYou can send a photo now or go back to the menu.',
        'info_text': 'ℹ️ *About this bot*\n\nThis bot extracts color palettes from images using advanced algorithms.\n\nMade with ❤️ for designers and creatives.',

        # --- Help ---
        'help_text': '📖 *How to use the bot:*\n\n1. *Send me a photo* - I will automatically extract the dominant colors\n2. *Customize* - Use `/colors <number>` or the menu to change the number of colors\n   (from {min_colors} to {max_colors})\n3. *Supported formats* - JPEG, PNG, WebP\n\nThe bot uses machine learning algorithms to identify the most representative colors.',

        # --- Colors ---
        'colors_set_success': '✅ Number of colors set to: {num_colors}',
        'colors_out_of_range': '❌ Enter a number between {min_colors} and {max_colors}',
        'colors_invalid_number': '❌ Enter a valid number between {min_colors} and {max_colors}',
        'colors_menu_title': '🎨 *Set number of colors*\n\nSelect how many colors you want to extract from images:\n*Range:* {min_colors} - {max_colors} colors\n*Current:* {current_colors} colors\n\nUse the buttons below to set it. The ✅ mark shows the current setting.',
        'colors_menu_title_updated': '✅ *Number of colors set to: {num_colors}*\n\nSelect how many colors you want to extract from images:\n*Range:* {min_colors} - {max_colors} colors\n*Current:* {num_colors} colors\n\nUse the buttons below to change it. The ✅ mark shows the current setting.',
        'colors_button': '{emoji}{num} colors',
        'colors_invalid_alert': '❌ Invalid number. Must be between {min_colors} and {max_colors}',

        # --- Accessibility / Harmony / Figma ---
        'accessibility_title': '♿ *WCAG Accessibility Analysis*',
        'harmony_title': '🎯 *Color Harmony Analysis*',
        'figma_caption': '🎨 Design Tokens for Figma!\n\nImport this file into Figma:\nPlugins → Tokens Studio for Figma → Load',
        'figma_caption_short': '🎨 Design Tokens for Figma!',

        # --- CSS ---
        'css_title': '🎨 *Generated CSS variables*',
        'css_duplicates_removed': '✅ Removed {count} duplicate colors',
        'css_duplicates_present': '⚠️ {count} duplicate colors present',
        'css_note_hue': '🎯 Hue-based naming',
        'css_note_seq': '🔢 Sequential naming',
        'css_note_no_dedupe': '⚠️ Deduplication disabled',
        'css_unknown_arg': '❓ Unrecognized argument: `{arg}`\n\n*Available formats:* json, scss, less, tailwind\n*Available flags:* `--hue`, `--seq`, `--no-dedupe`\n\n*Examples:*\n`/css json --hue`\n`/css tailwind --no-dedupe`',
        'css_too_few_colors': '⚠️ Palette with only {count} colors.\nAt least 3 colors are needed to generate CSS.\n\nSend another photo or increase the number with /colors.',

        # --- Photo ---
        'photo_extract_error': '❌ Could not extract colors from the image.',
        'photo_processing_error': '❌ An error occurred while processing the image. Please try again with a different image.',
        'photo_palette_title': '🎨 *Extracted {type_colors} color palette:*',
        'photo_color_line': '{index}. **{name}**\n   • HEX: `{hex}`\n   • RGB: `{rgb}`\n\n',
        'photo_configure_hint': '_Configure with_ `/colors <{min_colors}-{max_colors}>`',
        'photo_type_complementary': 'complementary',
        'photo_type_empty': '',
    },

    'es': {
        # --- Bienvenida / menú ---
        'welcome_title': '🎨 *¡Bienvenido al Color Palette Bot!*',
        'welcome_body': 'Envíame una foto y extraeré una paleta de colores dominantes.\n\n',
        'settings_current': '*Configuración actual:*\n• Colores extraídos: {num_colors}\n\n',
        'welcome_commands': '*Comandos disponibles:*\n/start - Mensaje de bienvenida\n/help - Guía de uso\n/colors <número> - Establece el número de colores ({min_colors}-{max_colors})\n\n*Ejemplo:* `/colors 5` para 5 colores',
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
        'error_generic': '❌ Se produjo un error inesperado. Inténtalo de nuevo más tarde.',
        'upload_photo_text': '📸 *Envíame una foto para extraer los colores*\n\nPuedes enviar una foto ahora o volver al menú.',
        'info_text': 'ℹ️ *Información sobre el bot*\n\nEste bot extrae paletas de colores de imágenes usando algoritmos avanzados.\n\nHecho con ❤️ para diseñadores y creativos.',

        # --- Ayuda ---
        'help_text': '📖 *Cómo usar el bot:*\n\n1. *Envíame una foto* - Extraeré automáticamente los colores dominantes\n2. *Personaliza* - Usa `/colors <número>` o el menú para cambiar el número de colores\n   (de {min_colors} a {max_colors})\n3. *Formatos compatibles* - JPEG, PNG, WebP\n\nEl bot usa algoritmos de machine learning para identificar los colores más representativos.',

        # --- Colores ---
        'colors_set_success': '✅ Número de colores establecido en: {num_colors}',
        'colors_out_of_range': '❌ Introduce un número entre {min_colors} y {max_colors}',
        'colors_invalid_number': '❌ Introduce un número válido entre {min_colors} y {max_colors}',
        'colors_menu_title': '🎨 *Establecer número de colores*\n\nSelecciona cuántos colores quieres extraer de las imágenes:\n*Rango:* {min_colors} - {max_colors} colores\n*Actual:* {current_colors} colores\n\nUsa los botones de abajo para establecerlo. La marca ✅ indica la configuración actual.',
        'colors_menu_title_updated': '✅ *Número de colores establecido en: {num_colors}*\n\nSelecciona cuántos colores quieres extraer de las imágenes:\n*Rango:* {min_colors} - {max_colors} colores\n*Actual:* {num_colors} colores\n\nUsa los botones de abajo para cambiarlo. La marca ✅ indica la configuración actual.',
        'colors_button': '{emoji}{num} colores',
        'colors_invalid_alert': '❌ Número no válido. Debe estar entre {min_colors} y {max_colors}',

        # --- Accesibilidad / Armonía / Figma ---
        'accessibility_title': '♿ *Análisis de accesibilidad WCAG*',
        'harmony_title': '🎯 *Análisis de armonía cromática*',
        'figma_caption': '🎨 Design Tokens para Figma!\n\nImporta este archivo en Figma:\nPlugins → Tokens Studio for Figma → Load',
        'figma_caption_short': '🎨 Design Tokens para Figma!',

        # --- CSS ---
        'css_title': '🎨 *Variables CSS generadas*',
        'css_duplicates_removed': '✅ Se eliminaron {count} colores duplicados',
        'css_duplicates_present': '⚠️ {count} colores duplicados presentes',
        'css_note_hue': '🎯 Nomenclatura por tonalidad',
        'css_note_seq': '🔢 Nomenclatura secuencial',
        'css_note_no_dedupe': '⚠️ Deduplicación desactivada',
        'css_unknown_arg': '❓ Argumento no reconocido: `{arg}`\n\n*Formatos disponibles:* json, scss, less, tailwind\n*Flags disponibles:* `--hue`, `--seq`, `--no-dedupe`\n\n*Ejemplos:*\n`/css json --hue`\n`/css tailwind --no-dedupe`',
        'css_too_few_colors': '⚠️ Paleta con solo {count} colores.\nSe necesitan al menos 3 colores para generar CSS.\n\nEnvía otra foto o aumenta el número con /colors.',

        # --- Foto ---
        'photo_extract_error': '❌ No se pudieron extraer colores de la imagen.',
        'photo_processing_error': '❌ Se produjo un error al procesar la imagen. Inténtalo de nuevo con otra imagen.',
        'photo_palette_title': '🎨 *Paleta de colores {type_colors} extraída:*',
        'photo_color_line': '{index}. **{name}**\n   • HEX: `{hex}`\n   • RGB: `{rgb}`\n\n',
        'photo_configure_hint': '_Configura con_ `/colors <{min_colors}-{max_colors}>`',
        'photo_type_complementary': 'complementarios',
        'photo_type_empty': '',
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
    text = strings.get(key, key)  # fallback alla chiave stessa
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return text