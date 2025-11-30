from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from sklearn.cluster import MiniBatchKMeans
import io
import logging
import os
from dotenv import load_dotenv
import colorsys
import aiohttp
import asyncio

# Carica le variabili d'ambiente
load_dotenv()

# Configura il logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Costanti configurabili
DEFAULT_COLORS = 6
MAX_COLORS = 10
MIN_COLORS = 3
MAX_IMAGE_SIZE = (1000, 1000)

class ColorPaletteBot:
    def __init__(self):
        self.session = None
    
    async def init_session(self):
        """Inizializza la sessione aiohttp"""
        self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Chiude la sessione aiohttp"""
        if self.session:
            await self.session.close()

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /start"""
        welcome_text = (
            "🎨 *Benvenuto nel Color Palette Bot!*\n\n"
            "Inviami una foto e io ti estrarrei una palette di colori dominanti.\n\n"
            "*Comandi disponibili:*\n"
            "/start - Messaggio di benvenuto\n"
            "/help - Guida all'uso\n"
            "/colors <numero> - Imposta il numero di colori (3-10)\n\n"
            "*Esempio:* `/colors 5` per 5 colori"
        )
        await update.message.reply_text(welcome_text, parse_mode='Markdown')

    async def help_command(self, Update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /help"""
        help_text = (
            "📖 *Come usare il bot:*\n\n"
            "1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n"
            "2. *Personalizza* - Usa `/colors <numero>` per cambiare il numero di colori (3-10)\n"
            "3. *Formati supportati* - JPEG, PNG, WebP\n\n"
            "Il bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi nell'immagine."
        )
        await update.message.reply_text(help_text, parse_mode='Markdown')

    async def set_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        if not context.args:
            await update.message.reply_text(
                f"🎯 Numero attuale di colori: {context.user_data.get('num_colors', DEFAULT_COLORS)}\n"
                f"Usa: `/colors <numero>` dove <numero> è tra {MIN_COLORS} e {MAX_COLORS}",
                parse_mode='Markdown'
            )
            return
        
        try:
            num_colors = int(context.args[0])
            if MIN_COLORS <= num_colors <= MAX_COLORS:
                context.user_data['num_colors'] = num_colors
                await update.message.reply_text(
                    f"✅ Numero di colori impostato a: {num_colors}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"❌ Per favore inserisci un numero tra {MIN_COLORS} e {MAX_COLORS}",
                    parse_mode='Markdown'
                )
        except ValueError:
            await update.message.reply_text(
                "❌ Per favore inserisci un numero valido",
                parse_mode='Markdown'
            )

    def rgb_to_hex(self, rgb):
        """Converte RGB in HEX"""
        return '#{:02x}{:02x}{:02x}'.format(*rgb)

    def get_color_name(self, rgb):
        """Stima il nome approssimativo del colore"""
        r, g, b = [x/255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        
        if v < 0.2:
            return "Nero"
        elif v > 0.8 and s < 0.2:
            return "Bianco"
        elif s < 0.2:
            return "Grigio"
        elif h < 0.04 or h > 0.96:
            return "Rosso"
        elif h < 0.1:
            return "Arancione"
        elif h < 0.2:
            return "Giallo"
        elif h < 0.4:
            return "Verde"
        elif h < 0.5:
            return "Ciano"
        elif h < 0.7:
            return "Blu"
        elif h < 0.9:
            return "Viola"
        else:
            return "Rosa"

    def create_palette_image(self, colors, color_names):
        """Crea un'immagine della palette di colori"""
        num_colors = len(colors)
        swatch_size = 200
        margin = 20
        text_height = 60
        
        img_width = num_colors * swatch_size
        img_height = swatch_size + text_height + margin
        
        # Crea immagine con sfondo bianco
        palette_img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(palette_img)
        
        # Prova a caricare un font, altrimenti usa default
        try:
            font = ImageFont.truetype("arial.ttf", 20)
            small_font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Disegna gli swatch dei colori
        for i, (color, name) in enumerate(zip(colors, color_names)):
            x1 = i * swatch_size
            y1 = 0
            x2 = x1 + swatch_size
            y2 = swatch_size
            
            # Rettangolo colore
            draw.rectangle([x1, y1, x2, y2], fill=tuple(color))
            
            # Testo informativo
            hex_code = self.rgb_to_hex(color)
            text_y = swatch_size + 10
            
            # Nome colore
            draw.text((x1 + 10, text_y), name, fill='black', font=font)
            # Valore HEX
            draw.text((x1 + 10, text_y + 25), hex_code, fill='gray', font=small_font)
            # Valore RGB
            rgb_text = f"RGB{tuple(color)}"
            draw.text((x1 + 10, text_y + 45), rgb_text, fill='gray', font=small_font)
        
        return palette_img

    def get_colors_kmeans(self, image, num_colors=6):
        """Estrae i colori dominanti usando K-Means"""
        # Ridimensiona l'immagine per ottimizzare le prestazioni
        image.thumbnail(MAX_IMAGE_SIZE, Image.Resampling.LANCZOS)
        
        # Converte in array numpy
        pixels = np.array(image)
        pixels = pixels.reshape(-1, 3)
        
        # Rimuove pixel trasparenti (se presenti)
        if image.mode == 'RGBA':
            alpha_channel = pixels[:, 3]
            pixels = pixels[alpha_channel > 128, :3]
        
        # Applica K-Means
        kmeans = MiniBatchKMeans(
            n_clusters=num_colors, 
            n_init=10, 
            random_state=42,
            max_iter=100,
            batch_size=1024
        )
        kmeans.fit(pixels)
        
        # Ordina i colori per frequenza
        unique, counts = np.unique(kmeans.labels_, return_counts=True)
        color_freq = list(zip(kmeans.cluster_centers_, counts))
        color_freq.sort(key=lambda x: x[1], reverse=True)
        
        # Restituisce solo i colori (senza frequenze)
        return [color.astype(int) for color, freq in color_freq]

    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce l'invio di foto"""
        user = update.message.from_user
        logger.info(f"Foto ricevuta da {user.first_name} (ID: {user.id})")
        
        # Mostra "typing" action
        await update.message.chat.send_action(action="typing")
        
        try:
            # Scarica la foto
            photo_file = await update.message.photo[-1].get_file()
            photo_bytes = io.BytesIO()
            await photo_file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)
            
            # Processa l'immagine
            with Image.open(photo_bytes) as img:
                # Converti in RGB
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Numero di colori (default o dalle preferenze utente)
                num_colors = context.user_data.get('num_colors', DEFAULT_COLORS)
                
                # Estrai colori
                colors = self.get_colors_kmeans(img, num_colors)
                
                if not colors:
                    await update.message.reply_text("❌ Non è stato possibile estrarre colori dall'immagine.")
                    return
                
                # Genera nomi dei colori
                color_names = [self.get_color_name(color) for color in colors]
                
                # Crea risposta testuale
                response = "🎨 *Palette di colori estratta:*\n\n"
                for i, (color, name) in enumerate(zip(colors, color_names), 1):
                    hex_code = self.rgb_to_hex(color)
                    response += f"{i}. **{name}**\n"
                    response += f"   • HEX: `{hex_code}`\n"
                    response += f"   • RGB: `{tuple(color)}`\n\n"
                
                response += f"_Configura con_ `/colors <1-{MAX_COLORS}>`"
                
                # Crea e invia l'immagine della palette
                palette_img = self.create_palette_image(colors, color_names)
                
                img_bytes = io.BytesIO()
                palette_img.save(img_bytes, format='PNG', optimize=True)
                img_bytes.seek(0)
                
                await update.message.reply_photo(
                    photo=img_bytes,
                    caption=response,
                    parse_mode='Markdown'
                )
                
                logger.info(f"Palette inviata a {user.first_name} con {len(colors)} colori")
                
        except Exception as e:
            logger.error(f"Errore processing image per {user.id}: {e}", exc_info=True)
            await update.message.reply_text(
                "❌ Si è verificato un errore durante l'elaborazione dell'immagine. "
                "Riprova con un'immagine diversa."
            )

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce gli errori"""
        logger.error(f"Errore: {context.error}", exc_info=True)
        
        if update and update.message:
            try:
                await update.message.reply_text(
                    "❌ Si è verificato un errore imprevisto. Riprova più tardi."
                )
            except:
                pass

    def setup_handlers(self, application):
        """Configura gli handler"""
        # Comandi
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("colors", self.set_colors))
        
        # Messaggi
        application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, self.handle_photo))
        
        # Error handler
        application.add_error_handler(self.error_handler)

async def main():
    """Avvia il bot"""
    token = os.getenv('BOT_TOKEN')
    if not token:
        raise ValueError("BOT_TOKEN non trovato nelle variabili d'ambiente")
    
    # Crea istanza del bot
    bot = ColorPaletteBot()
    
    # Configura l'applicazione
    application = ApplicationBuilder().token(token).build()
    bot.setup_handlers(application)
    
    # Inizializza sessioni
    await bot.init_session()
    
    try:
        logger.info("Bot avviato...")
        await application.run_polling()
    finally:
        await bot.close_session()

if __name__ == '__main__':
    asyncio.run(main())