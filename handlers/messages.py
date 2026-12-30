import io
import logging
from typing import List, Optional, Tuple

from PIL import Image
from telegram import Update
from telegram.ext import ContextTypes

from services.color_extractor import ColorExtractor
from services.palette_generator import PaletteGenerator
from utils.color_utils import get_color_name, rgb_to_hex
from utils.translations import DEFAULT_LANG, t
from utils.user_preferences import UserPreferences

logger = logging.getLogger(__name__)


class MessageHandlers:
    """Gestisce i messaggi (foto)"""

    def __init__(
        self,
        config,
        color_extractor: ColorExtractor,
        palette_generator: PaletteGenerator,
        user_preferences: UserPreferences,
    ):
        self.config = config
        self.color_extractor = color_extractor
        self.palette_generator = palette_generator
        self.default_colors = config.default_colors
        self.user_prefs = user_preferences

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _get_lang(self, user_id: Optional[int]) -> str:
        if user_id is None:
            return DEFAULT_LANG
        try:
            return self.user_prefs.get_lang(user_id, DEFAULT_LANG)
        except Exception:
            return DEFAULT_LANG

    def _generate_text_response(
        self,
        colors: List[Tuple[int, int, int]],
        num_colors: int,
        lang: str,
        type_colors: str = '',
    ) -> str:
        """Genera la risposta testuale con i dettagli dei colori"""
        title = t('photo_palette_title', lang, type_colors=type_colors)
        response = f"{title}\n\n"
        for i, color in enumerate(colors, 1):
            name = get_color_name(color, lang)
            hex_code = rgb_to_hex(color)
            response += t(
                'photo_color_line', lang,
                index=i, name=name, hex=hex_code, rgb=color,
            )
        response += t(
            'photo_configure_hint', lang,
            min_colors=self.config.min_colors,
            max_colors=self.config.max_colors,
        )
        return response

    # ------------------------------------------------------------------
    # Handler foto
    # ------------------------------------------------------------------
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce l'invio di foto"""
        message = update.message
        if message is None:
            logger.warning("handle_photo: update.message è None")
            return

        user = message.from_user
        if user is None:
            logger.warning("handle_photo: message.from_user è None")
            return

        user_id = user.id
        user_name = user.first_name or str(user_id)
        lang = self._get_lang(user_id)

        logger.info(f"Foto ricevuta da {user_name} (ID: {user_id})")

        try:
            await message.chat.send_action(action="typing")
        except Exception as e:
            logger.debug(f"send_action typing fallito: {e}")

        try:
            if not message.photo:
                await message.reply_text(t('photo_extract_error', lang))
                return

            photo_file = await message.photo[-1].get_file()
            photo_bytes = io.BytesIO()
            await photo_file.download_to_memory(photo_bytes)
            photo_bytes.seek(0)

            with Image.open(photo_bytes) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                num_colors = self.user_prefs.get_num_colors(
                    user_id, self.default_colors
                )

                # Estrai colori (restituisce dizionario con 'colors' e 'complementars')
                result = self.color_extractor.extract_colors_kmeans(img, num_colors)

                if not result:
                    await message.reply_text(t('photo_extract_error', lang))
                    return

                extracted_colors: List[Tuple[int, int, int]] = [
                    (int(c[0]), int(c[1]), int(c[2]))
                    for c in result.get('colors', [])
                ]
                complementars: List[Tuple[int, int, int]] = [
                    (int(c[0]), int(c[1]), int(c[2]))
                    for c in result.get('complementars', [])
                ]

                # Salva solo la lista dei colori estratti
                self.user_prefs.set_last_colors(user_id, extracted_colors)
                logger.info(
                    f"Palette salvata per utente {user_id}: "
                    f"{len(extracted_colors)} colori"
                )

                # Genera risposte testuali
                response = self._generate_text_response(
                    extracted_colors, num_colors, lang
                )
                response_2 = self._generate_text_response(
                    complementars, num_colors, lang,
                    type_colors=t('photo_type_complementary', lang),
                )

                # Genera immagini palette
                palette_img = self.palette_generator.create_palette_image(
                    extracted_colors
                )
                img_bytes = self.palette_generator.palette_to_bytes(palette_img)

                palette_img_2 = self.palette_generator.create_palette_image(
                    complementars
                )
                img_bytes_2 = self.palette_generator.palette_to_bytes(palette_img_2)

                # Invia le palette
                await message.reply_photo(
                    photo=img_bytes,
                    caption=response,
                    parse_mode='Markdown',
                )
                await message.reply_photo(
                    photo=img_bytes_2,
                    caption=response_2,
                    parse_mode='Markdown',
                )

                logger.info(
                    f"Palette inviata a {user_name} con "
                    f"{len(extracted_colors)} colori"
                )

        except Exception as e:
            logger.error(
                f"Errore processing image per {user_id}: {e}", exc_info=True
            )
            try:
                await message.reply_text(t('photo_processing_error', lang))
            except Exception as e2:
                logger.error(f"Impossibile inviare messaggio di errore: {e2}")