# Importa le librerie necessarie
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image
import numpy as np
from sklearn.cluster import MiniBatchKMeans
import io
import logging
import os
from dotenv import load_dotenv

# Carica le variabili d'ambiente dal file .env
load_dotenv()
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

# Funzione per estrarre i colori
def get_colors_kmeans(image, num_colors=6):
    # Ridimensiona l'immagine per velocizzare l'elaborazione
    image = image.resize((200, 200), Image.Resampling.LANCZOS)

    # Converte l'immagine in un array di pixel e normalizza i valori
    pixels = np.array(image)
    pixels = pixels.reshape(-1, 3)

    # Applica l'algoritmo K-Means per raggruppare i colori
    kmeans = MiniBatchKMeans(n_clusters=num_colors, n_init=10, random_state=0)
    kmeans.fit(pixels)

    # Restituisce i colori dominanti (i centri dei cluster)
    return kmeans.cluster_centers_

# Funzione per elaborare l'immagine
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestisce l'invio di foto."""
    photo_file = await update.message.photo[-1].get_file()

    # Scarica l'immagine in un buffer di memoria invece di salvarla su disco
    photo_bytes = io.BytesIO()
    await photo_file.download_to_memory(photo_bytes)
    photo_bytes.seek(0)

    try:
        img = Image.open(photo_bytes)

        # Converte l'immagine in modalità RGB se non lo è già
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # Ottieni la palette di colori usando K-Means
        palette_rgb = get_colors_kmeans(img)

        response = "🎨 **La tua palette di colori:**\n\n"
        for color_rgb in palette_rgb:
            # Arrotonda i valori a interi
            color_int = tuple(np.round(color_rgb).astype(int))
            # Converte RGB in HEX
            hex_color = '#%02x%02x%02x' % color_int
            response += f"• **RGB:** {color_int} | **HEX:** {hex_color}\n"

        await update.message.reply_text(response, parse_mode='Markdown')

    except Exception as e:
        logging.error(f"Errore nell'elaborazione dell'immagine: {e}")
        await update.message.reply_text("Si è verificato un errore inaspettato. Per favore, riprova.")

# Funzione principale per avviare il bot
def main():
    """Avvia il bot."""
    token = os.getenv('BOT_TOKEN')
    application = ApplicationBuilder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo))

    application.run_polling()

if __name__ == '__main__':
    main()