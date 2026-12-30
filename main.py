import logging
from typing import Dict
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
        
        # Handlers
        user_prefs = UserPreferences(database=Database())
        self.command_handlers = CommandHandlers(self.config, user_prefs)
        self.message_handlers = MessageHandlers(
            self.config, 
            self.color_extractor, 
            self.palette_generator,
            user_prefs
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
        # Messaggi (foto)
        self.application.add_handler(
            MessageHandler(filters.PHOTO & ~filters.COMMAND, self.message_handlers.handle_photo)
        )
        
        # Error handler
        self.application.add_error_handler(self._error_handler)
    
    async def _error_handler(self, update, context):
        """Gestisce gli errori"""
        logger.error(f"Errore: {context.error}", exc_info=True)
        
        if update and hasattr(update, 'message') and update.message:
            try:
                await update.message.reply_text(
                    "❌ Si è verificato un errore imprevisto. Riprova più tardi."
                )
            except:
                pass
    
    def run(self):
        """Avvia il bot"""
        logger.info("Bot avviato...")
        self.application.run_polling()

    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce i callback dei pulsanti inline"""
        query = update.callback_query
        if query:
            await query.answer()
        
        command_handlers = self.command_handlers        
        if query.data == 'help':
            await command_handlers.help_command(update, context)
        elif query.data == 'set_colors':
            await command_handlers.set_user_colors(update, context)
        elif query.data.startswith('colors_'):
            num_colors = int(query.data.split('_')[1])
            await command_handlers.handle_colors_callback(update, context, num_colors)
        elif query.data == 'back_to_menu':
            await command_handlers.start(update, context)
        elif query.data == 'upload_photo':
            await query.message.edit_text(
                "📸 *Inviami una foto per estrarre i colori*\n\n"
                "Puoi inviare una foto ora o tornare al menu.",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
                ]])
            )
        elif query.data == 'info':
            await query.message.edit_text(
                "ℹ️ *Informazioni sul bot*\n\n"
                "Questo bot estrae palette di colori da immagini usando algoritmi avanzati.\n\n"
                "Sviluppato con ❤️ per designer e creativi.",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
                ]])
            )
        elif query.data == 'accessibility':
            await command_handlers.accessibility_command(update, context)
        elif query.data == 'harmony':
            await command_handlers.harmony_command(update, context)
        elif query.data == 'export_figma':
            await command_handlers.export_figma_command(update, context)
        elif query.data == 'css':
            await command_handlers.css_command(update, context)
        elif query.data.startswith('lang_'):
            code = query.data.split('_')[1]
            self.user_prefs.set_lang(query.from_user.id, code)
            await query.answer(t('language_changed', code, lang_name=LANGUAGE_NAMES[code]), show_alert=True)
            # mostra di nuovo il menu lingue aggiornato
            await self._send_or_edit_message(
                update,
                t('language_title', code),
                reply_markup=self._create_language_menu(code)
            )

def main():
    """Funzione principale"""
    bot = ColorPaletteBot()
    bot.run()

if __name__ == '__main__':
    main()