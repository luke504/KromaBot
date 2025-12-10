from PIL import Image, ImageDraw, ImageFont
from typing import List, Tuple
import io

import numpy as np
from services.css_generator import CSSFormat, CSSGenerator
from utils.color_utils import get_color_name, get_hsl_analysis, hsv_to_rgb, sort_colors_by_hsv, rgb_to_hex, rgb_to_hsv, rgb_to_hsl, format_hsl, format_hsv

class PaletteGenerator:
    """Generatore di immagini palette"""
    
    def __init__(self):
        self.swatch_size = 200
        self.margin = 20
        self.text_height = 60
        self.css_generator = CSSGenerator()

        
    def create_palette_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine della palette di colori"""
        num_colors = len(colors)
        swatch_size = self.swatch_size
        margin = self.margin
        text_height = self.text_height + 20  # Aumentato per includere il nome del colore
        
        img_width = num_colors * swatch_size
        img_height = swatch_size + text_height + margin
        
        # Crea immagine con sfondo bianco
        palette_img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(palette_img)
        
        # Prova a caricare i font
        title_font = self._load_font(20)
        hex_font = self._load_font(16)
        info_font = self._load_font(14)
        
        # Ordina i colori per una visualizzazione più naturale
        sorted_colors = sort_colors_by_hsv(colors) 
        
        # Disegna gli swatch dei colori
        for i, color in enumerate(sorted_colors):
            x1 = i * swatch_size
            y1 = 0
            x2 = x1 + swatch_size
            y2 = swatch_size
            
            # Rettangolo colore
            draw.rectangle([x1, y1, x2, y2], fill=color)
            
            # Ottieni il nome del colore
            color_name = get_color_name(color)
            
            # Testo informativo
            text_y = swatch_size + 5
            
            # Nome del colore (centrato)
            name_width = draw.textlength(color_name, font=title_font)
            draw.text((x1 + (swatch_size - name_width) // 2, text_y), 
                    color_name, fill='black', font=title_font)
            
            # Valore HEX
            hex_code = rgb_to_hex(color)
            hex_width = draw.textlength(hex_code, font=hex_font)
            draw.text((x1 + (swatch_size - hex_width) // 2, text_y + 25), 
                    hex_code, fill='darkgray', font=hex_font)
            
            # HSL (sotto HEX)
            hsl = rgb_to_hsl(color)
            hsl_text = format_hsl(hsl)
            hsl_width = draw.textlength(hsl_text, font=info_font)
            draw.text((x1 + (swatch_size - hsl_width) // 2, text_y + 45), 
                    hsl_text, fill='gray', font=info_font)
            
            # HSV (sotto HSL)
            hsv = rgb_to_hsv(color)
            hsv_text = format_hsv(hsv)
            hsv_width = draw.textlength(hsv_text, font=info_font)
            draw.text((x1 + (swatch_size - hsv_width) // 2, text_y + 65), 
                    hsv_text, fill='gray', font=info_font)
        
        return palette_img
    def _load_font(self, size: int):
        """Carica un font, usa default se non disponibile"""
        try:
            return ImageFont.truetype("arial.ttf", size)
        except:
            return ImageFont.load_default()
    
    def palette_to_bytes(self, palette_image: Image.Image) -> io.BytesIO:
        """Converte l'immagine palette in bytes"""
        img_bytes = io.BytesIO()
        palette_image.save(img_bytes, format='PNG', optimize=True)
        img_bytes.seek(0)
        return img_bytes

    def create_hsl_analysis_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine di analisi HSL/HSV dettagliata"""
        num_colors = len(colors)
        
        # Dimensioni dell'immagine
        block_width = 300
        block_height = 150
        img_width = min(block_width * 2, 600)  # Massimo 2 colonne
        img_height = ((num_colors + 1) // 2) * block_height
        
        img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Font
        title_font = self._load_font(16)
        text_font = self._load_font(12)
        small_font = self._load_font(10)
        
        for i, color in enumerate(colors):
            row = i // 2
            col = i % 2
            
            x = col * block_width
            y = row * block_height
            
            # Rettangolo colore
            color_rect = [x + 10, y + 10, x + 70, y + 70]
            draw.rectangle(color_rect, fill=color)
            
            # Informazioni testuali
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
                draw.text((text_x, y + 10 + (j * 15)), line, fill='black', font=text_font)
        
        return img
    def create_hsl_wheel_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine a ruota dei colori mostrando le tonalità"""
        size = 400
        img = Image.new('RGB', (size, size), 'white')
        draw = ImageDraw.Draw(img)
        
        # Centro della ruota
        center_x, center_y = size // 2, size // 2
        radius = 150
        
        # Disegna la ruota dei colori semplificata
        for angle in range(360):
            # Calcola colore per questa tonalità
            rgb = hsv_to_rgb((angle, 100, 100))
            
            # Calcola posizione
            rad = angle * 3.14159 / 180
            x1 = center_x + (radius - 20) * np.cos(rad)
            y1 = center_y + (radius - 20) * np.sin(rad)
            x2 = center_x + radius * np.cos(rad)
            y2 = center_y + radius * np.sin(rad)
            
            # Disegna segmento
            draw.line([(x1, y1), (x2, y2)], fill=rgb, width=3)
        
        # Aggiungi i colori della palette
        for color in colors:
            hsl = rgb_to_hsl(color)
            hue = hsl[0]
            
            # Calcola posizione
            rad = hue * 3.14159 / 180
            x = center_x + (radius - 40) * np.cos(rad)
            y = center_y + (radius - 40) * np.sin(rad)
            
            # Disegna punto
            draw.ellipse([(x-10, y-10), (x+10, y+10)], fill=color, outline='black')
        
        return img