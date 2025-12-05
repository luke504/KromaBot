import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, PicklePersistence
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from config import BotConfig
from handlers.commands import CommandHandlers
from handlers.messages import MessageHandlers
from services.color_extractor import ColorExtractor
from services.palette_generator import PaletteGenerator
from utils.user_preferences import UserPreferences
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
        self.user_settings: Dict[int, Dict] = {} 
        # Servizi
        self.color_extractor = ColorExtractor(self.config.max_image_size)
        self.palette_generator = PaletteGenerator()
        
        # Handlers
        user_prefs = UserPreferences()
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
        self.application.add_handler(CommandHandler("colors", self.command_handlers.colors_command))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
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
        await query.answer()
        
        command_handlers = CommandHandlers(self.config)  # Assumendo che config sia definito
        
        if query.data == 'help':
            await command_handlers.help_command(update, context)
        elif query.data == 'set_colors':
            await command_handlers.colors_command(update, context)
        elif query.data.startswith('colors_'):
            num_colors = int(query.data.split('_')[1])
            # Qui gestisci l'impostazione dei colori
            await query.message.edit_text(
                f"✅ Impostati {num_colors} colori per l'estrazione!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')
                ]])
            )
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

def main():
    """Funzione principale"""
    bot = ColorPaletteBot()
    bot.run()

if __name__ == '__main__':
    main()