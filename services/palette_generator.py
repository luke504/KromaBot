import math
import io
import os
import logging
from PIL import Image, ImageDraw, ImageFont
from typing import List, Tuple, Union

from services.css_generator import CSSGenerator
from utils.color_utils import (
    DEFAULT_LANG, get_color_name, get_hsl_analysis, hsv_to_rgb, sort_colors_by_hsv, 
    rgb_to_hex, rgb_to_hsv, rgb_to_hsl, format_hsl, format_hsv
)

logger = logging.getLogger(__name__)

class PaletteGenerator:
    """Generatore di immagini palette con gestione sicura dei font"""
    
    def __init__(self):
        self.swatch_size = 200
        self.margin = 20
        self.text_height = 80 
        self.css_generator = CSSGenerator()
        
        # Cache dei font per evitare I/O ripetuto
        self._fonts = {}
        # Percorso relativo per un font bundled nel repository
        self._font_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'fonts')
        
    def _load_font(self, size: int) -> Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]:
        """Carica un font con cache e fallback sicuro"""
        if size in self._fonts:
            return self._fonts[size]
            
        # 1. Prova a caricare il font Open Source bundled (es. Inter-Regular.ttf)
        bundled_font_path = os.path.join(self._font_dir, 'Inter-Regular.ttf')
        
        try:
            if os.path.exists(bundled_font_path):
                font = ImageFont.truetype(bundled_font_path, size)
            else:
                # 2. Fallback a font di sistema (raramente presente in Docker slim)
                font = ImageFont.truetype("arial.ttf", size)
                
            self._fonts[size] = font
            return font
            
        except Exception as e:
            # 3. Fallback estremo (Attenzione: load_default() non supporta textlength() 
            # nelle versioni base, ma Pillow 10+ include DejaVu Sans di default)
            logger.warning(f"Impossibile caricare font TrueType ({e}). Uso fallback Pillow.")
            font = ImageFont.load_default()
            self._fonts[size] = font
            return font
    
    def create_palette_image(self, colors: List[Tuple[int, int, int]], lang: str = DEFAULT_LANG) -> Image.Image:
        """Crea un'immagine della palette di colori"""
        if not colors:
            logger.warning("Tentativo di generare palette con lista colori vuota")
            return Image.new('RGB', (400, 200), 'white')

        num_colors = len(colors)
        swatch_size = self.swatch_size
        text_height = self.text_height
        
        img_width = num_colors * swatch_size
        img_height = swatch_size + text_height + self.margin
        
        palette_img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(palette_img)
        
        title_font = self._load_font(20)
        hex_font = self._load_font(16)
        info_font = self._load_font(14)
        
        sorted_colors = sort_colors_by_hsv(colors) 
        
        for i, color in enumerate(sorted_colors):
            x1 = i * swatch_size
            y1 = 0
            x2 = x1 + swatch_size
            y2 = swatch_size
            
            draw.rectangle([x1, y1, x2, y2], fill=color)
            
            color_name = get_color_name(color, lang=lang)
            text_y = swatch_size + 10
            
            # Nome
            name_width = draw.textlength(color_name, font=title_font)
            draw.text((x1 + (swatch_size - name_width) // 2, text_y), 
                    color_name, fill='black', font=title_font)
            
            # HEX
            hex_code = rgb_to_hex(color)
            hex_width = draw.textlength(hex_code, font=hex_font)
            draw.text((x1 + (swatch_size - hex_width) // 2, text_y + 25), 
                    hex_code, fill='darkgray', font=hex_font)
            
            # HSL
            hsl = rgb_to_hsl(color)
            hsl_text = format_hsl(hsl)
            hsl_width = draw.textlength(hsl_text, font=info_font)
            draw.text((x1 + (swatch_size - hsl_width) // 2, text_y + 45), 
                    hsl_text, fill='gray', font=info_font)
            
            # HSV
            hsv = rgb_to_hsv(color)
            hsv_text = format_hsv(hsv)
            hsv_width = draw.textlength(hsv_text, font=info_font)
            draw.text((x1 + (swatch_size - hsv_width) // 2, text_y + 65), 
                    hsv_text, fill='gray', font=info_font)
        
        return palette_img

    def palette_to_bytes(self, palette_image: Image.Image) -> io.BytesIO:
        """Converte l'immagine palette in bytes"""
        img_bytes = io.BytesIO()
        palette_image.save(img_bytes, format='PNG', optimize=True)
        img_bytes.seek(0)
        return img_bytes

    def create_hsl_wheel_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine a ruota dei colori"""
        size = 400
        img = Image.new('RGB', (size, size), 'white')
        draw = ImageDraw.Draw(img)
        
        center_x, center_y = size // 2, size // 2
        radius = 150
        
        # Disegna la ruota usando math.radians per precisione
        for angle in range(360):
            rgb = hsv_to_rgb((angle, 100, 100))
            rad = math.radians(angle)
            
            x1 = center_x + (radius - 20) * math.cos(rad)
            y1 = center_y + (radius - 20) * math.sin(rad)
            x2 = center_x + radius * math.cos(rad)
            y2 = center_y + radius * math.sin(rad)
            
            draw.line([(x1, y1), (x2, y2)], fill=rgb, width=3)
        
        # Aggiungi i colori della palette
        for color in colors:
            hsl = rgb_to_hsl(color)
            hue = hsl[0]
            rad = math.radians(hue)
            
            x = center_x + (radius - 40) * math.cos(rad)
            y = center_y + (radius - 40) * math.sin(rad)
            
            draw.ellipse([(x-10, y-10), (x+10, y+10)], fill=color, outline='black', width=2)
        
        return img

    def create_hsl_analysis_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine di analisi HSL/HSV dettagliata"""
        if not colors:
            return Image.new('RGB', (400, 200), 'white')
            
        num_colors = len(colors)
        block_width = 300
        block_height = 150
        img_width = min(block_width * 2, 600)
        img_height = ((num_colors + 1) // 2) * block_height
        
        img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(img)
        
        text_font = self._load_font(12)
        
        for i, color in enumerate(colors):
            row = i // 2
            col = i % 2
            
            x = col * block_width
            y = row * block_height
            
            draw.rectangle([x + 10, y + 10, x + 70, y + 70], fill=color, outline='lightgray')
            
            analysis = get_hsl_analysis(color)
            text_x = x + 80
            
            info = [
                f"HEX: {analysis['hex']}",
                f"RGB: {color}",
                f"HSL: {analysis['hsl_formatted']}",
                f"HSV: {analysis['hsv_formatted']}",
                f"Tonalità: {analysis['hue_category']}",
                f"Saturazione: {analysis['saturation_category']}",
                f"Luminosità: {analysis['lightness_category']}"
            ]
            
            for j, line in enumerate(info):
                draw.text((text_x, y + 10 + (j * 18)), line, fill='black', font=text_font)
        
        return img