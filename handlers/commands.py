import io
import json
import logging
import os
import tempfile
from typing import List, Optional, Tuple

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from services.accessibility_checker import AccessibilityChecker
from services.css_generator import CSSFormat, CSSGenerator
from services.figma_exporter import FigmaExporter
from services.harmony_detector import HarmonyDetector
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

    # ------------------------------------------------------------------
    # Menu
    # ------------------------------------------------------------------
    def _create_main_menu(self, lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
        keyboard = [
            [InlineKeyboardButton(t('menu_send_photo', lang), callback_data='upload_photo')],
            [
                InlineKeyboardButton(t('menu_num_colors', lang), callback_data='set_colors'),
                InlineKeyboardButton(t('menu_accessibility', lang), callback_data='accessibility'),
            ],
            [
                InlineKeyboardButton(t('menu_harmony', lang), callback_data='harmony'),
                InlineKeyboardButton(t('menu_export_figma', lang), callback_data='export_figma'),
            ],
            [
                InlineKeyboardButton(t('menu_css', lang), callback_data='css'),
                InlineKeyboardButton(t('menu_help', lang), callback_data='help'),
                InlineKeyboardButton(t('menu_info', lang), callback_data='info'),
                InlineKeyboardButton(t('language_title', lang), callback_data='language'),
            ],
        ]
        return InlineKeyboardMarkup(keyboard)

    def _create_colors_menu(self, user_id: int, lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
        """Crea il menu per selezione numero colori"""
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
                    t('colors_button', lang, emoji=emoji, num=i),
                    callback_data=f'colors_{i}',
                ))
            if i + 1 <= self.max_colors:
                emoji = "✅ " if (i + 1) == current_num else ""
                row.append(InlineKeyboardButton(
                    t('colors_button', lang, emoji=emoji, num=i + 1),
                    callback_data=f'colors_{i + 1}',
                ))
            keyboard.append(row)

        keyboard.append([InlineKeyboardButton(
            t('menu_back', lang),
            callback_data='back_to_menu',
        )])
        return InlineKeyboardMarkup(keyboard)

    def _create_language_menu(self, current_lang: str = 'it') -> InlineKeyboardMarkup:
        keyboard = []
        for code, name in LANGUAGE_NAMES.items():
            emoji = "✅ " if code == current_lang else ""
            keyboard.append([
                InlineKeyboardButton(f"{emoji}{name}", callback_data=f'lang_{code}')
            ])
        keyboard.append([InlineKeyboardButton(
            t('menu_back', current_lang),
            callback_data='back_to_menu',
        )])
        return InlineKeyboardMarkup(keyboard)

    def _create_back_menu(self, lang: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([[
            InlineKeyboardButton(t('menu_back', lang), callback_data='back_to_menu')
        ]])

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _get_user(self, update: Update):
        """Estrae l'utente da update.message o update.callback_query"""
        if update.message:
            return update.message.from_user
        if update.callback_query:
            return update.callback_query.from_user
        return None

    def _get_lang(self, user_id: Optional[int]) -> str:
        if user_id is None:
            return DEFAULT_LANG
        try:
            return self.user_prefs.get_lang(user_id, DEFAULT_LANG)
        except Exception:
            return DEFAULT_LANG

    async def _send_or_edit_message(
        self,
        update: Update,
        text: str,
        reply_markup: Optional[InlineKeyboardMarkup] = None,
        parse_mode: Optional[str] = None,
    ) -> None:
        """
        Invia un nuovo messaggio o modifica quello esistente.
        Gestisce automaticamente sia comandi che callback.
        """
        if parse_mode is None:
            if any(ch in text for ch in ['*', '_', '`', '[']):
                parse_mode = 'Markdown'

        if update.message:
            await update.message.reply_text(
                text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
            )
            return

        if update.callback_query:
            query = update.callback_query
            msg = query.message
            if msg is None:
                # Niente messaggio da modificare: rispondi nella chat dell'utente
                await query.from_user.send_message(
                    text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup,
                )
                return
            try:
                await query.get_bot().edit_message_text(
                    chat_id=msg.chat.id,
                    message_id=msg.message_id,
                    text=text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup,
                )
            except BadRequest as e:
                logger.info(f"edit_text non possibile, invio nuovo messaggio: {e}")
                try:
                    await query.get_bot().send_message(
                        chat_id=msg.chat.id,
                        text=text,
                        parse_mode=parse_mode,
                        reply_markup=reply_markup,
                    )
                except Exception as e2:
                    logger.error(f"Impossibile inviare messaggio di fallback: {e2}")
            return

        logger.warning("Update non contiene né message né callback_query")

    async def _safe_reply_document(
        self,
        update: Update,
        document,
        filename: str,
        caption: str,
        parse_mode: Optional[str] = None,
    ) -> None:
        """Invia un documento gestendo sia message che callback_query."""
        if update.message:
            await update.message.reply_document(
                document=document,
                filename=filename,
                caption=caption,
                parse_mode=parse_mode,
            )
            return
        if update.callback_query:
            msg = update.callback_query.message
            if msg is None:
                await update.callback_query.from_user.send_document(
                    document=document,
                    filename=filename,
                    caption=caption,
                    parse_mode=parse_mode,
                )
                return
            await update.callback_query.get_bot().send_document(
                chat_id=msg.chat.id,
                document=document,
                filename=filename,
                caption=caption,
                parse_mode=parse_mode,
            )
            return
        logger.warning("_safe_reply_document: update senza message né callback_query")

    # ------------------------------------------------------------------
    # Comandi
    # ------------------------------------------------------------------
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /start"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /start")
            return

        lang = self._get_lang(user.id)
        current_colors = self.user_prefs.get_num_colors(user.id, self.default_colors)

        welcome_text = (
            t('welcome_title', lang) + "\n\n"
            + t('welcome_body', lang)
            + t('settings_current', lang, num_colors=current_colors)
            + t('welcome_commands', lang, min_colors=self.min_colors, max_colors=self.max_colors)
        )
        await self._send_or_edit_message(update, welcome_text, self._create_main_menu(lang))

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /help - funziona anche da callback"""
        user = self._get_user(update)
        lang = self._get_lang(user.id if user else None)
        help_text = t(
            'help_text', lang,
            min_colors=self.min_colors,
            max_colors=self.max_colors,
        )
        await self._send_or_edit_message(update, help_text)

    async def set_user_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /colors")
            return

        user_id = user.id
        lang = self._get_lang(user_id)

        # Comando /colors con argomento
        if update.message and context.args:
            try:
                num_colors = int(context.args[0])
            except ValueError:
                await update.message.reply_text(
                    t('colors_invalid_number', lang,
                      min_colors=self.min_colors, max_colors=self.max_colors),
                    parse_mode='Markdown',
                )
                return

            if self.min_colors <= num_colors <= self.max_colors:
                self.user_prefs.set_num_colors(user_id, num_colors)
                logger.info(f"Utente {user_id} ha impostato {num_colors} colori via comando")
                await update.message.reply_text(
                    t('colors_set_success', lang, num_colors=num_colors),
                    parse_mode='Markdown',
                )
            else:
                await update.message.reply_text(
                    t('colors_out_of_range', lang,
                      min_colors=self.min_colors, max_colors=self.max_colors),
                    parse_mode='Markdown',
                )
            return

        # Menu inline o comando senza argomenti
        current_colors = self.user_prefs.get_num_colors(user_id, self.default_colors)
        colors_text = t(
            'colors_menu_title', lang,
            min_colors=self.min_colors,
            max_colors=self.max_colors,
            current_colors=current_colors,
        )
        await self._send_or_edit_message(
            update, colors_text, self._create_colors_menu(user_id, lang)
        )

    async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user = self._get_user(update)
        if not user:
            return
        current_lang = self._get_lang(user.id)
        await self._send_or_edit_message(
            update,
            t('language_title', current_lang),
            reply_markup=self._create_language_menu(current_lang),
        )

    def get_num_colors_for_user(self, user_id: int) -> int:
        """Restituisce il numero di colori per l'utente"""
        return self.user_prefs.get_num_colors(user_id, self.default_colors)

    async def handle_colors_callback(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        num_colors: int,
    ):
        """Gestisce la callback per la selezione dei colori"""
        query = update.callback_query
        if not query:
            return
        user = query.from_user
        lang = self._get_lang(user.id)

        if not (self.min_colors <= num_colors <= self.max_colors):
            await query.answer(
                t('colors_invalid_alert', lang,
                  min_colors=self.min_colors, max_colors=self.max_colors),
                show_alert=True,
            )
            return

        self.user_prefs.set_num_colors(user.id, num_colors)
        logger.info(f"Utente {user.id} ha impostato {num_colors} colori via menu")

        colors_text = t(
            'colors_menu_title_updated', lang,
            num_colors=num_colors,
            min_colors=self.min_colors,
            max_colors=self.max_colors,
        )
        await self._send_or_edit_message(
            update, colors_text, self._create_colors_menu(user.id, lang)
        )

    # ------------------------------------------------------------------
    # Accessibilità
    # ------------------------------------------------------------------
    async def accessibility_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Comando /accessibility - Analizza accessibilità WCAG"""
        user = self._get_user(update)
        if not user:
            return
        lang = self._get_lang(user.id)

        last_colors = self.user_prefs.get_last_colors(user.id)
        if not last_colors:
            await self._send_or_edit_message(
                update,
                t('no_palette', lang),
                reply_markup=self._create_back_menu(lang),
            )
            return

        colors: List[Tuple[int, int, int]] = [
            (int(c[0]), int(c[1]), int(c[2])) for c in last_colors
        ]

        analysis = self.accessibility_checker.analyze_palette_accessibility(colors)
        report = self.accessibility_checker.format_accessibility_report(analysis, lang)
        await self._send_or_edit_message(
            update,
            report,
            parse_mode='Markdown',
            reply_markup=self._create_back_menu(lang),
        )

    # ------------------------------------------------------------------
    # Armonia
    # ------------------------------------------------------------------
    async def harmony_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Comando /harmony - Rileva armonia cromatica"""
        user = self._get_user(update)
        if not user:
            return
        lang = self._get_lang(user.id)

        last_colors = self.user_prefs.get_last_colors(user.id)
        if not last_colors:
            await self._send_or_edit_message(
                update,
                t('no_palette', lang),
                reply_markup=self._create_back_menu(lang),
            )
            return

        analysis = self.harmony_detector.detect_harmony(last_colors, lang)
        report = self.harmony_detector.format_harmony_report(analysis, lang)

        await self._send_or_edit_message(
            update,
            report,
            parse_mode='Markdown',
            reply_markup=self._create_back_menu(lang),
        )

    # ------------------------------------------------------------------
    # Export Figma
    # ------------------------------------------------------------------
    async def export_figma_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Comando /figma - Esporta palette per Figma"""
        user = self._get_user(update)
        if not user:
            return
        lang = self._get_lang(user.id)

        last_colors = self.user_prefs.get_last_colors(user.id)
        if not last_colors:
            await self._send_or_edit_message(
                update,
                t('no_palette', lang),
                reply_markup=self._create_back_menu(lang),
            )
            return

        tokens = self.figma_exporter.export_to_figma_tokens(
            last_colors,
            palette_name=f"user-{user.id}-palette",
        )

        temp_path: Optional[str] = None
        try:
            with tempfile.NamedTemporaryFile(
                mode='w', suffix='.json', delete=False
            ) as f:
                json.dump(tokens, f, indent=2)
                temp_path = f.name

            with open(temp_path, 'rb') as doc:
                await self._safe_reply_document(
                    update,
                    document=doc,
                    filename='figma-tokens.json',
                    caption=t('figma_caption', lang),
                )
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except OSError as e:
                    logger.warning(f"Impossibile rimuovere {temp_path}: {e}")

    # ------------------------------------------------------------------
    # CSS
    # ------------------------------------------------------------------
    async def css_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /css - Genera variabili CSS dalla palette"""
        user = self._get_user(update)
        if not user:
            return
        lang = self._get_lang(user.id)

        last_colors = self.user_prefs.get_last_colors(user.id)
        if not last_colors:
            await self._send_or_edit_message(
                update,
                t('no_palette', lang),
                reply_markup=self._create_back_menu(lang),
            )
            return

        colors: List[Tuple[int, int, int]] = [
            (int(c[0]), int(c[1]), int(c[2])) for c in last_colors
        ]

        if len(colors) < 3:
            await self._send_or_edit_message(
                update,
                t('css_too_few_colors', lang, count=len(colors)),
            )
            return

        format_type = CSSFormat.CSS_CUSTOM_PROPERTIES
        naming_strategy = "sequential"
        dedupe = True

        valid_formats = {
            'json': CSSFormat.JSON,
            'scss': CSSFormat.SCSS_VARIABLES,
            'less': CSSFormat.LESS_VARIABLES,
            'tailwind': CSSFormat.TAILWIND_CONFIG,
            'css': CSSFormat.CSS_CUSTOM_PROPERTIES,
        }

        notes: List[str] = []

        if context.args:
            for arg in context.args:
                arg_lower = arg.lower()
                if arg_lower == '--hue':
                    naming_strategy = "hue_based"
                    notes.append(t('css_note_hue', lang))
                elif arg_lower == '--seq':
                    naming_strategy = "sequential"
                    notes.append(t('css_note_seq', lang))
                elif arg_lower == '--no-dedupe':
                    dedupe = False
                    notes.append(t('css_note_no_dedupe', lang))
                elif arg_lower in valid_formats:
                    format_type = valid_formats[arg_lower]
                else:
                    await self._send_or_edit_message(
                        update,
                        t('css_unknown_arg', lang, arg=arg),
                    )
                    return

        duplicates_count = len(colors) - len(set(colors))

        css_content = self.css_generator.generate_css_variables(
            colors,
            format_type=format_type,
            naming_strategy=naming_strategy,
            dedupe=dedupe,
        )

        if format_type == CSSFormat.JSON:
            content_str = json.dumps(css_content, indent=2)
            fence = "json"
        elif format_type == CSSFormat.TAILWIND_CONFIG:
            content_str = css_content if isinstance(css_content, str) else str(css_content)
            fence = "javascript"
        elif format_type == CSSFormat.SCSS_VARIABLES:
            content_str = css_content if isinstance(css_content, str) else str(css_content)
            fence = "scss"
        elif format_type == CSSFormat.LESS_VARIABLES:
            content_str = css_content if isinstance(css_content, str) else str(css_content)
            fence = "less"
        else:
            content_str = css_content if isinstance(css_content, str) else str(css_content)
            fence = "css"

        header_lines = [t('css_title', lang)]

        if dedupe and duplicates_count > 0:
            header_lines.append(t('css_duplicates_removed', lang, count=duplicates_count))
        elif not dedupe and duplicates_count > 0:
            header_lines.append(t('css_duplicates_present', lang, count=duplicates_count))

        if notes:
            header_lines.extend(notes)

        header = "\n".join(header_lines)

        if len(content_str) > 3500:
            extension_map = {
                CSSFormat.CSS_CUSTOM_PROPERTIES: 'css',
                CSSFormat.SCSS_VARIABLES: 'scss',
                CSSFormat.LESS_VARIABLES: 'less',
                CSSFormat.TAILWIND_CONFIG: 'js',
                CSSFormat.JSON: 'json',
            }
            extension = extension_map.get(format_type, 'txt')

            file_bytes = io.BytesIO(content_str.encode('utf-8'))
            file_bytes.seek(0)
            file_bytes.name = f"palette.{extension}"

            await self._safe_reply_document(
                update,
                document=file_bytes,
                filename=file_bytes.name,
                caption=header,
                parse_mode='Markdown',
            )
        else:
            response = f"{header}\n\n```{fence}\n{content_str}\n```"
            await self._send_or_edit_message(update, response)