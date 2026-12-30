import json
import logging
import os
import tempfile
from telegram.error import BadRequest
from services.accessibility_checker import AccessibilityChecker
from services.css_generator import CSSFormat, CSSGenerator
from services.figma_exporter import FigmaExporter
from services.harmony_detector import HarmonyDetector
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes

from utils.translations import DEFAULT_LANG, LANGUAGE_NAMES, t
from utils.user_preferences import UserPreferences

logger = logging.getLogger(__name__)


class CommandHandlers:
    """Gestisce i comandi del bot"""
    
    def __init__(self, config, user_preferences: UserPreferences):
        self.config = config
        self.default_colors = config.default_colors
        self.max_colors = config.max_colors
        self.min_colors = config.min_colors
        self.user_prefs = user_preferences
        self.accessibility_checker = AccessibilityChecker()
        self.harmony_detector = HarmonyDetector()
        self.figma_exporter = FigmaExporter()
        self.css_generator = CSSGenerator()

    
    def _create_main_menu(self) -> InlineKeyboardMarkup:
        """Crea il menu principale con pulsanti inline"""
        keyboard = [
            [InlineKeyboardButton("🎨 Invia una foto", callback_data='upload_photo')],
            [
                InlineKeyboardButton("⚙️ Numero colori", callback_data='set_colors'),
                InlineKeyboardButton("♿ Accessibilità", callback_data='accessibility')
            ],
            [
                InlineKeyboardButton("🎯 Armonia", callback_data='harmony'),
                InlineKeyboardButton("📤 Export Figma", callback_data='export_figma')
            ],
            [
                InlineKeyboardButton("🎨 CSS", callback_data='css'),
                InlineKeyboardButton("📖 Guida", callback_data='help'),
                InlineKeyboardButton("ℹ️ Info", callback_data='info'),
                InlineKeyboardButton("🌐 Lingua", callback_data='language')
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def _create_colors_menu(self, user_id: int) -> InlineKeyboardMarkup:
        """Crea il menu per selezione numero colori"""
        # Calcolo UNA SOLA VOLTA fuori dal loop
        current_num = (
            self.user_prefs.get_num_colors(user_id, self.default_colors)
            if user_id else self.default_colors
        )
        
        keyboard = []
        for i in range(self.min_colors, self.max_colors + 1, 2):
            row = []
            if i <= self.max_colors:
                emoji = "✅ " if i == current_num else ""
                row.append(InlineKeyboardButton(
                    f"{emoji}{i} colori",
                    callback_data=f'colors_{i}'
                ))
            if i + 1 <= self.max_colors:
                emoji = "✅ " if (i + 1) == current_num else ""
                row.append(InlineKeyboardButton(
                    f"{emoji}{i+1} colori",
                    callback_data=f'colors_{i+1}'
                ))
            keyboard.append(row)
        
        keyboard.append([InlineKeyboardButton(
            "↩️ Torna al menu",
            callback_data='back_to_menu'
        )])
        return InlineKeyboardMarkup(keyboard)
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /start"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /start")
            return
        
        current_colors = self.user_prefs.get_num_colors(user.id, self.default_colors)
        
        welcome_text = (
            "🎨 *Benvenuto nel Color Palette Bot!*\n\n"
            "Inviami una foto e io ti estrarrò una palette di colori dominanti.\n\n"
            "*Impostazioni attuali:*\n"
            f"• Colori estratti: {current_colors}\n\n"
            "*Comandi disponibili:*\n"
            "/start - Messaggio di benvenuto\n"
            "/help - Guida all'uso\n"
            f"/colors <numero> - Imposta il numero di colori ({self.min_colors}-{self.max_colors})\n\n"
            "*Esempio:* `/colors 5` per 5 colori"
        )
        
        reply_markup = self._create_main_menu()
        await self._send_or_edit_message(update, welcome_text, reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /help - ORA FUNZIONA ANCHE DA CALLBACK"""
        help_text = (
            "📖 *Come usare il bot:*\n\n"
            "1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n"
            "2. *Personalizza* - Usa `/colors <numero>` o il menu per cambiare il numero di colori\n"
            f"   (da {self.min_colors} a {self.max_colors})\n"
            "3. *Formati supportati* - JPEG, PNG, WebP\n\n"
            "Il bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi."
        )
        
        # FIX CRITICO: usa helper che gestisce sia message che callback_query
        await self._send_or_edit_message(update, help_text)
    
    async def set_user_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /colors")
            return
        
        user_id = user.id
        
        # Gestione per comando /colors con argomenti
        if update.message and context.args:
            try:
                num_colors = int(context.args[0])
                if self.min_colors <= num_colors <= self.max_colors:
                    self.user_prefs.set_num_colors(user_id, num_colors)
                    logger.info(f"Utente {user_id} ha impostato {num_colors} colori via comando")
                    
                    await update.message.reply_text(
                        f"✅ Numero di colori impostato a: {num_colors}",
                        parse_mode='Markdown'
                    )
                    return
                else:
                    await update.message.reply_text(
                        f"❌ Inserisci un numero tra {self.min_colors} e {self.max_colors}",
                        parse_mode='Markdown'
                    )
                    return
            except ValueError:
                await update.message.reply_text(
                    f"❌ Inserisci un numero valido tra {self.min_colors} e {self.max_colors}",
                    parse_mode='Markdown'
                )
                return
        
        # Gestione per menu inline o comando senza argomenti
        current_colors = self.user_prefs.get_num_colors(user_id, self.default_colors)
        
        colors_text = (
            f"🎨 *Imposta numero di colori*\n\n"
            f"Seleziona quanti colori vuoi estrarre dalle immagini:\n"
            f"*Range:* {self.min_colors} - {self.max_colors} colori\n"
            f"*Attuale:* {current_colors} colori\n\n"
            "Usa i pulsanti qui sotto per impostare. Il segno ✅ indica l'impostazione attuale."
        )
        
        reply_markup = self._create_colors_menu(user_id)
        await self._send_or_edit_message(update, colors_text, reply_markup)

    def _create_language_menu(self, current_lang: str = 'it') -> InlineKeyboardMarkup:
        keyboard = []
        for code, name in LANGUAGE_NAMES.items():
            emoji = "✅ " if code == current_lang else ""
            keyboard.append([
                InlineKeyboardButton(
                    f"{emoji}{name}",
                    callback_data=f'lang_{code}'
                )
            ])
        keyboard.append([InlineKeyboardButton(
            "↩️ Torna al menu",
            callback_data='back_to_menu'
        )])
        return InlineKeyboardMarkup(keyboard)

    async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user = self._get_user(update)
        if not user:
            return
        current_lang = self.user_prefs.get_lang(user.id, DEFAULT_LANG)
        await self._send_or_edit_message(
            update,
            t('language_title', current_lang),
            reply_markup=self._create_language_menu(current_lang)
        )
    
    def get_num_colors_for_user(self, user_id: int) -> int:
        """Restituisce il numero di colori per l'utente"""
        return self.user_prefs.get_num_colors(user_id, self.default_colors)
    
    async def handle_colors_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, num_colors: int):
        """Gestisce la callback per la selezione dei colori"""
        query = update.callback_query
        if query:
            user = query.from_user
        
        if self.min_colors <= num_colors <= self.max_colors:
            self.user_prefs.set_num_colors(user.id, num_colors)
            logger.info(f"Utente {user.id} ha impostato {num_colors} colori via menu")
            
            colors_text = (
                f"✅ *Numero di colori impostato a: {num_colors}*\n\n"
                f"Seleziona quanti colori vuoi estrarre dalle immagini:\n"
                f"*Range:* {self.min_colors} - {self.max_colors} colori\n"
                f"*Attuale:* {num_colors} colori\n\n"
                "Usa i pulsanti qui sotto per cambiare. Il segno ✅ indica l'impostazione attuale."
            )
            
            reply_markup = self._create_colors_menu(user.id)
            await query.message.edit_text(
                colors_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            await query.answer(
                f"❌ Numero non valido. Deve essere tra {self.min_colors} e {self.max_colors}",
                show_alert=True
            )
    
    # === HELPER METHODS (DRY - Don't Repeat Yourself) ===
    
    def _get_user(self, update: Update):
        """Estrae l'utente da update.message o update.callback_query"""
        if update.message:
            return update.message.from_user
        elif update.callback_query:
            return update.callback_query.from_user
        return None
    
    async def _send_or_edit_message(
        self,
        update: Update,
        text: str,
        reply_markup: InlineKeyboardMarkup = None,
        parse_mode: str = None
    ) -> None:
        """
        Invia un nuovo messaggio o modifica quello esistente.
        Gestisce automaticamente sia comandi che callback.
        """
        if parse_mode is None:
            markdown_chars = ['*', '_', '`', '[']
            if any(char in text for char in markdown_chars):
                parse_mode = 'Markdown'
    
        if update.message:
            await update.message.reply_text(
                text,
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
        elif update.callback_query:
            try:
                await update.callback_query.message.edit_text(
                    text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup
                )
            except BadRequest as e:
                # Il messaggio originale non è modificabile (cancellato, non modificato,
                # o troppo vecchio). Invia un nuovo messaggio invece di far fallire l'update.
                logger.info(f"edit_text non possibile, invio nuovo messaggio: {e}")
                await update.callback_query.message.reply_text(
                    text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup
                )
        else:
            logger.warning("Update non contiene né message né callback_query")

    async def accessibility_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Comando /accessibility - Analizza accessibilità WCAG"""
        user = self._get_user(update)
        if not user:
            return
        
        last_colors = self.user_prefs.get_last_colors(user.id)
        
        if not last_colors:
            await self._send_or_edit_message(
                update,
                "❌ Nessuna palette trovata. Invia prima una foto!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
                ]])
            )
            return
        
        # Assicura che i colori siano nel formato corretto
        colors = [tuple(int(c) for c in color) for color in last_colors]
        
        analysis = self.accessibility_checker.analyze_palette_accessibility(colors)
        report = self.accessibility_checker.format_accessibility_report(analysis)
        
        # Aggiungi pulsante "Torna al menu"
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
        ]])
        
        await self._send_or_edit_message(
            update, 
            report, 
            parse_mode='Markdown',
            reply_markup=keyboard
        )


    async def harmony_command(
        self, 
        update: Update, 
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Comando /harmony - Rileva armonia cromatica"""
        user = self._get_user(update)
        if not user:
            return
        
        last_colors = self.user_prefs.get_last_colors(user.id)
        
        if not last_colors:
            await self._send_or_edit_message(
                update,
                "❌ Nessuna palette trovata. Invia prima una foto con /start!"
            )
            return
        
        analysis = self.harmony_detector.detect_harmony(last_colors)
        report = self.harmony_detector.format_harmony_report(analysis)
        
        await self._send_or_edit_message(update, report, parse_mode='Markdown')


    async def export_figma_command(
        self, 
        update: Update, 
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Comando /figma - Esporta palette per Figma"""
        user = self._get_user(update)
        if not user:
            return
        
        last_colors = self.user_prefs.get_last_colors(user.id)
        
        if not last_colors:
            await self._send_or_edit_message(
                update,
                "❌ Nessuna palette trovata. Invia prima una foto con /start!"
            )
            return
        
        # Genera token
        tokens = self.figma_exporter.export_to_figma_tokens(
            last_colors,
            palette_name=f"user-{user.id}-palette"
        )
        
        # Salva temporaneamente
        import tempfile
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.json', 
            delete=False
        ) as f:
            json.dump(tokens, f, indent=2)
            temp_path = f.name
        
        # Invia file all'utente
        if update.message:
            await update.message.reply_document(
                document=open(temp_path, 'rb'),
                filename='figma-tokens.json',
                caption="🎨 Design Tokens per Figma!\n\n"
                        "Importa questo file in Figma:\n"
                        "Plugins → Tokens Studio for Figma → Load"
            )
        elif update.callback_query:
            await update.callback_query.message.reply_document(
                document=open(temp_path, 'rb'),
                filename='figma-tokens.json',
                caption="🎨 Design Tokens per Figma!"
            )
        
        # Cleanup
        import os
        os.unlink(temp_path)

    async def css_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /css - Genera variabili CSS dalla palette"""
        user = self._get_user(update)
        if not user:
            return
        
        last_colors = self.user_prefs.get_last_colors(user.id)
        
        if not last_colors:
            await self._send_or_edit_message(
                update,
                "❌ Nessuna palette trovata. Invia prima una foto!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
                ]])
            )
            return
        
        # Converte e valida i colori
        colors = [tuple(int(c) for c in color) for color in last_colors]
        
        if len(colors) < 3:
            await self._send_or_edit_message(
                update,
                f"⚠️ Palette con solo {len(colors)} colori.\n"
                f"Servono almeno 3 colori per generare CSS.\n\n"
                f"Invia un'altra foto o aumenta il numero con /colors."
            )
            return
        
        # === PARSING ARGOMENTI ===
        format_type = CSSFormat.CSS_CUSTOM_PROPERTIES
        naming_strategy = "sequential"  # Default
        dedupe = True                    # ✅ Deduplicazione ATTIVA di default
        
        valid_formats = {
            'json': CSSFormat.JSON,
            'scss': CSSFormat.SCSS_VARIABLES,
            'less': CSSFormat.LESS_VARIABLES,
            'tailwind': CSSFormat.TAILWIND_CONFIG,
            'css': CSSFormat.CSS_CUSTOM_PROPERTIES
        }
        
        notes = []  # Note da mostrare all'utente
        
        if context.args:
            for arg in context.args:
                arg_lower = arg.lower()
                
                # Gestione flags
                if arg_lower == '--hue':
                    naming_strategy = "hue_based"
                    notes.append("🎯 Naming per tonalità")
                elif arg_lower == '--seq':
                    naming_strategy = "sequential"
                    notes.append("🔢 Naming sequenziale")
                elif arg_lower == '--no-dedupe':
                    dedupe = False
                    notes.append("⚠️ Deduplicazione disattivata")
                # Gestione formato
                elif arg_lower in valid_formats:
                    format_type = valid_formats[arg_lower]
                else:
                    # Argomento non riconosciuto: suggerimento
                    await self._send_or_edit_message(
                        update,
                        f"❓ Argomento non riconosciuto: `{arg}`\n\n"
                        f"*Formati disponibili:* json, scss, less, tailwind\n"
                        f"*Flags disponibili:* `--hue`, `--seq`, `--no-dedupe`\n\n"
                        f"*Esempi:*\n"
                        f"`/css json --hue`\n"
                        f"`/css tailwind --no-dedupe`"
                    )
                    return
        
        # Conta i duplicati PRIMA della generazione (per info all'utente)
        duplicates_count = len(colors) - len(set(colors))
        
        # Genera le variabili CSS
        css_content = self.css_generator.generate_css_variables(
            colors,
            format_type=format_type,
            naming_strategy=naming_strategy,
            dedupe=dedupe
        )
        
        # Prepara il contenuto in base al formato
        if format_type == CSSFormat.JSON:
            import json
            content_str = json.dumps(css_content, indent=2)
            fence = "json"
        elif format_type == CSSFormat.TAILWIND_CONFIG:
            content_str = css_content
            fence = "javascript"
        elif format_type == CSSFormat.SCSS_VARIABLES:
            content_str = css_content
            fence = "scss"
        elif format_type == CSSFormat.LESS_VARIABLES:
            content_str = css_content
            fence = "less"
        else:
            content_str = css_content
            fence = "css"
        
        # Costruisci l'intestazione con le note
        header_lines = [f"🎨 *Variabili CSS generate*"]
        
        if dedupe and duplicates_count > 0:
            header_lines.append(
                f"✅ Rimossi {duplicates_count} colori duplicati"
            )
        elif not dedupe and duplicates_count > 0:
            header_lines.append(
                f"⚠️ {duplicates_count} colori duplicati presenti"
            )
        
        if notes:
            header_lines.extend(notes)
        
        header = "\n".join(header_lines)
        
        # Output: file se troppo lungo, altrimenti messaggio inline
        if len(content_str) > 3500:
            import io
            extension_map = {
                CSSFormat.CSS_CUSTOM_PROPERTIES: 'css',
                CSSFormat.SCSS_VARIABLES: 'scss',
                CSSFormat.LESS_VARIABLES: 'less',
                CSSFormat.TAILWIND_CONFIG: 'js',
                CSSFormat.JSON: 'json'
            }
            extension = extension_map.get(format_type, 'txt')
            
            file_bytes = io.BytesIO(content_str.encode('utf-8'))
            file_bytes.seek(0)
            file_bytes.name = f"palette.{extension}"
            
            await update.message.reply_document(
                document=file_bytes,
                caption=header,
                parse_mode='Markdown'
            )
        else:
            response = f"{header}\n\n```{fence}\n{content_str}\n```"
            await self._send_or_edit_message(update, response)