from typing import Optional
from telegram import Update
from telegram.ext import ContextTypes, filters
from PIL import Image
import io
import logging
from services.color_extractor import ColorExtractor
from services.palette_generator import PaletteGenerator
from utils import user_preferences
from utils.color_utils import get_color_name, rgb_to_hex
from handlers.commands import CommandHandlers

logger = logging.getLogger(__name__)

class MessageHandlers:
    """Gestisce i messaggi (foto)"""
    
    def __init__(self, config, color_extractor: ColorExtractor, palette_generator: PaletteGenerator, user_preferences: user_preferences.UserPreferences):
        self.config = config
        self.color_extractor = color_extractor
        self.palette_generator = palette_generator
        self.default_colors = config.default_colors
        self.user_prefs = user_preferences  
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce l'invio di foto"""
        user = update.message.from_user
        logger.info(f"Foto ricevuta da {user.first_name} (ID: {user.id})")
        
        await update.message.chat.send_action(action="typing")
        
        try:
            photo_file = await update.message.photo[-1].get_file()
            photo_bytes = io.BytesIO()
            await photo_file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)
            
            with Image.open(photo_bytes) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                num_colors = self.user_prefs.get_num_colors(user.id, self.default_colors)
                
                # Estrai colori (restituisce dizionario con 'colors' e 'complementars')
                result = self.color_extractor.extract_colors_kmeans(img, num_colors)
                
                if not result:
                    await update.message.reply_text("❌ Non è stato possibile estrarre colori dall'immagine.")
                    return
                
                # Estrai le liste dal dizionario
                extracted_colors = result.get('colors', [])
                complementars = result.get('complementars', [])
                
                # CORREZIONE: Salva solo la lista dei colori estratti (non l'intero dizionario)
                self.user_prefs.set_last_colors(user.id, extracted_colors)
                logger.info(f"Palette salvata per utente {user.id}: {len(extracted_colors)} colori")
                
                # Genera risposte testuali
                response = self._generate_text_response(extracted_colors, num_colors)
                response_2 = self._generate_text_response(complementars, num_colors, 'complementari')
                
                # Genera immagini palette
                palette_img = self.palette_generator.create_palette_image(extracted_colors)
                img_bytes = self.palette_generator.palette_to_bytes(palette_img)
                
                palette_img_2 = self.palette_generator.create_palette_image(complementars)
                img_bytes_2 = self.palette_generator.palette_to_bytes(palette_img_2)
                
                # Invia le palette
                await update.message.reply_photo(
                    photo=img_bytes,
                    caption=response,
                    parse_mode='Markdown'
                )
                await update.message.reply_photo(
                    photo=img_bytes_2,
                    caption=response_2,
                    parse_mode='Markdown'
                )
                
                logger.info(f"Palette inviata a {user.first_name} con {len(extracted_colors)} colori")
                
        except Exception as e:
            logger.error(f"Errore processing image per {user.id}: {e}", exc_info=True)
            await update.message.reply_text(
                "❌ Si è verificato un errore durante l'elaborazione dell'immagine. "
                "Riprova con un'immagine diversa."
            )
    
    def _generate_text_response(self, colors, num_colors, type_colors=''):
        """Genera la risposta testuale con i dettagli dei colori"""
        response = f"""🎨 *Palette di colori {type_colors} estratta:*\n\n"""
        for i, color in enumerate(colors, 1):
            name = get_color_name(color)
            hex_code = rgb_to_hex(color)
            response += f"{i}. **{name}**\n"
            response += f"   • HEX: `{hex_code}`\n"
            response += f"   • RGB: `{color}`\n\n"
        
        response += f"_Configura con_ `/colors <{self.config.min_colors}-{self.config.max_colors}>`"
        return response