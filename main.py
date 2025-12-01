import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from dotenv import load_dotenv

from config import BotConfig
from handlers.commands import CommandHandlers
from handlers.messages import MessageHandlers
from services.color_extractor import ColorExtractor
from services.palette_generator import PaletteGenerator

# Carica le variabili d'ambiente
load_dotenv()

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
        self.command_handlers = CommandHandlers(self.config)
        self.message_handlers = MessageHandlers(
            self.config, 
            self.color_extractor, 
            self.palette_generator
        )
        
        # Applicazione Telegram
        self.application = ApplicationBuilder().token(self.config.token).build()
        
        # Configura handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Configura gli handler del bot"""
        # Comandi
        self.application.add_handler(CommandHandler("start", self.command_handlers.start))
        self.application.add_handler(CommandHandler("help", self.command_handlers.help_command))
        self.application.add_handler(CommandHandler("colors", self.command_handlers.set_colors))
        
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

def main():
    """Funzione principale"""
    bot = ColorPaletteBot()
    bot.run()

if __name__ == '__main__':
    main()