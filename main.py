# Importa le librerie necessarie
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from modern_colorthief import get_palette
from PIL import Image
import io
import logging
import os

# Configura il logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Definizione dei comandi di base
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestisce il comando /start."""
    await update.message.reply_text('Ciao! Invia un\'immagine e ti restituirò una palette di colori.')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestisce il comando /help."""
    await update.message.reply_text('Invia un\'immagine per estrarre la palette colori. Puoi anche usare /start e /help.')

# Funzione per elaborare l'immagine
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestisce l'invio di foto."""
    photo_file = await update.message.photo[-1].get_file()
    temp_file_path = "temp_photo.jpg"
    await photo_file.download_to_drive(temp_file_path)

    try:
        img = Image.open(temp_file_path)

        # Estrai la palette con modern_colorthief
        palette = get_palette(img, color_count=6)

        # Formatta il messaggio di risposta
        response = "🎨 **La tua palette di colori:**\n\n"
        for color_rgb in palette:
            # Converte RGB in HEX
            hex_color = '#%02x%02x%02x' % color_rgb
            response += f"• **RGB:** {color_rgb} | **HEX:** {hex_color}\n"

        await update.message.reply_text(response, parse_mode='Markdown')

    except Exception as e:
        logging.error(f"Errore nell'elaborazione dell'immagine: {e}")
        await update.message.reply_text("Si è verificato un errore. Per favore, riprova.")
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

# Funzione principale per avviare il bot
def main():
    """Avvia il bot."""
    application = ApplicationBuilder().token("8388053882:AAFMX72lmeLySjZV5ssKQmUExQiT-dIxr1g").build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo))

    application.run_polling()

if __name__ == '__main__':
    main()