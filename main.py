import logging
from typing import Dict, Optional
from telegram.error import BadRequest
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, PicklePersistence
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from config import BotConfig
from handlers.commands import CommandHandlers
from handlers.messages import MessageHandlers
from services.color_extractor import ColorExtractor
from services.palette_generator import PaletteGenerator
from utils.user_preferences import UserPreferences
from utils.database import Database
from utils.translations import DEFAULT_LANG, LANGUAGE_NAMES, t

# Carica le variabili d'ambiente
load_dotenv()
persistence = PicklePersistence(filepath='bot_data')

# Configura il logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ColorPaletteBot:
    """Bot principale per l'estrazione di palette di colori"""
    
    def __init__(self):
        # Configurazione
        self.config = BotConfig.from_env()
        # Servizi
        self.color_extractor = ColorExtractor(self.config.max_image_size)
        self.palette_generator = PaletteGenerator()
        self.user_prefs = UserPreferences(database=Database())

        self.command_handlers = CommandHandlers(self.config, self.user_prefs)
        self.message_handlers = MessageHandlers(
            self.config, 
            self.color_extractor, 
            self.palette_generator,
            self.user_prefs
        )
        
        # Applicazione Telegram
        self.application = ApplicationBuilder().token(self.config.token).persistence(persistence).build()
        
        # Configura handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Configura gli handler del bot"""
        # Comandi
        self.application.add_handler(CommandHandler("start", self.command_handlers.start))
        self.application.add_handler(CommandHandler("help", self.command_handlers.help_command))
        self.application.add_handler(CommandHandler("colors", self.command_handlers.set_user_colors))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        self.application.add_handler(CommandHandler("css", self.command_handlers.css_command))
        self.application.add_handler(CommandHandler("harmony", self.command_handlers.harmony_command))
        self.application.add_handler(CommandHandler("accessibility", self.command_handlers.accessibility_command))
        self.application.add_handler(CommandHandler("export_figma",self.command_handlers.export_figma_command))
        self.application.add_handler(CommandHandler("language", self.command_handlers.language_command))
        # Messaggi (foto)
        self.application.add_handler(
            MessageHandler(filters.PHOTO & ~filters.COMMAND, self.message_handlers.handle_photo)
        )
        
        # Error handler
        self.application.add_error_handler(self._error_handler)
    
    def _get_lang(self, user_id: Optional[int]) -> str:
        """Restituisce la lingua dell'utente, con fallback a DEFAULT_LANG."""
        if user_id is None:
            return DEFAULT_LANG
        try:
            return self.user_prefs.get_lang(user_id, DEFAULT_LANG)
        except Exception:
            return DEFAULT_LANG

    async def _safe_edit(
        self,
        query,
        context: ContextTypes.DEFAULT_TYPE,
        text: str,
        reply_markup: Optional[InlineKeyboardMarkup] = None,
        parse_mode: str = 'Markdown',
    ) -> None:
        """
        Modifica il messaggio associato a una callback query in modo sicuro.
        Usa l'API del bot (chat_id + message_id) per funzionare anche con
        InaccessibleMessage. In caso di BadRequest invia un nuovo messaggio.
        """
        msg = query.message
        if msg is None:
            # Non c'è messaggio da modificare: prova a rispondere nella chat
            if query.from_user is not None:
                await context.bot.send_message(
                    chat_id=query.from_user.id,
                    text=text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup,
                )
            return

        try:
            await context.bot.edit_message_text(
                chat_id=msg.chat.id,
                message_id=msg.message_id,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
            )
        except BadRequest as e:
            error_str = str(e).lower()
            if "message is not modified" in error_str:
                logger.info("Messaggio già aggiornato, nessuna azione")
                return
            logger.info(f"edit_message_text non possibile, invio nuovo messaggio: {e}")
            try:
                await context.bot.send_message(
                    chat_id=msg.chat.id,
                    text=text,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup,
                )
            except Exception as e2:
                logger.error(f"Impossibile inviare messaggio di fallback: {e2}")

    # ------------------------------------------------------------------
    # Error handler
    # ------------------------------------------------------------------
    async def _error_handler(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce gli errori"""
        logger.error(f"Errore: {context.error}", exc_info=True)

        if not isinstance(update, Update):
            return

        user = update.effective_user
        lang = self._get_lang(user.id if user else None)
        message_text = t('error_generic', lang)

        try:
            if update.message is not None:
                await update.message.reply_text(message_text)
            elif update.callback_query is not None:
                await update.callback_query.answer(message_text, show_alert=True)
        except Exception:
            pass
    
    def run(self):
        """Avvia il bot"""
        logger.info("Bot avviato...")
        self.application.run_polling()

    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce i callback dei pulsanti inline"""
        query = update.callback_query
        if not query:
            return

        command_handlers = self.command_handlers
        data = query.data or ""
        ch = self.command_handlers
        if data.startswith('lang_'):
            code = data.split('_', 1)[1]
            logger.info(f"[LANG] set_lang user={query.from_user.id} code={code}")
            # Salva la lingua
            try:
                self.user_prefs.set_lang(query.from_user.id, code)
            except Exception as e:
                logger.error(f"Errore set_lang per {query.from_user.id}: {e}")

            # Alert di conferma
            lang_name = LANGUAGE_NAMES.get(code, code)
            await query.answer(
                t('language_changed', code, lang_name=lang_name),
                show_alert=True,
            )

            # Aggiorna il menu lingue
            await self._safe_edit(
                query,
                context,
                t('language_title', code),
                reply_markup=ch._create_language_menu(code),
            )
            return

        # Per tutti gli altri rami: answer "silenzioso" di default
        await query.answer()

        if data == 'help':
            await ch.help_command(update, context)

        elif data == 'set_colors':
            await ch.set_user_colors(update, context)

        elif data.startswith('colors_'):
            try:
                num_colors = int(data.split('_', 1)[1])
            except (ValueError, IndexError):
                logger.warning(f"Callback colors_ non valida: {data}")
                return
            await ch.handle_colors_callback(update, context, num_colors)

        elif data == 'back_to_menu':
            await ch.start(update, context)

        elif data == 'upload_photo':
            lang = self._get_lang(query.from_user.id)
            await self._safe_edit(
                query,
                context,
                t('upload_photo_text', lang),
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton(t('menu_back', lang), callback_data='back_to_menu')
                ]]),
            )

        elif data == 'info':
            lang = self._get_lang(query.from_user.id)
            await self._safe_edit(
                query,
                context,
                t('info_text', lang),
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton(t('menu_back', lang), callback_data='back_to_menu')
                ]]),
            )

        elif data == 'accessibility':
            await ch.accessibility_command(update, context)

        elif data == 'harmony':
            await ch.harmony_command(update, context)

        elif data == 'export_figma':
            await ch.export_figma_command(update, context)

        elif data == 'language':
            await ch.language_command(update, context)

        elif data == 'css':
            await ch.css_command(update, context)

        else:
            logger.warning(f"Callback data non riconosciuta: {data}")

def main():
    """Funzione principale"""
    bot = ColorPaletteBot()
    bot.run()


if __name__ == '__main__':
    main()