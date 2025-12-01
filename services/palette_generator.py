from PIL import Image, ImageDraw, ImageFont
from typing import List, Tuple
import io
from utils.color_utils import get_color_name, sort_colors_by_hsv, rgb_to_hex

class PaletteGenerator:
    """Generatore di immagini palette"""
    
    def __init__(self):
        self.swatch_size = 200
        self.margin = 20
        self.text_height = 60
        
    def create_palette_image(self, colors: List[Tuple[int, int, int]]) -> Image.Image:
        """Crea un'immagine della palette di colori"""
        num_colors = len(colors)
        swatch_size = self.swatch_size
        margin      = self.margin
        text_height = self.text_height
        
        img_width = num_colors * swatch_size
        img_height = swatch_size + text_height + margin
        
        # Crea immagine con sfondo bianco
        palette_img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(palette_img)
        
        # Prova a caricare i font
        font = self._load_font(20)
        small_font = self._load_font(16)
        
        # Genera nomi dei colori
        color_names = [get_color_name(color) for color in colors]
        
        # Ordina i colori per una visualizzazione più naturale
        sorted_colors = sort_colors_by_hsv(colors)
        
        # Disegna gli swatch dei colori
        for i, (color, name) in enumerate(zip(sorted_colors, color_names)):
            x1 = i * swatch_size
            y1 = 0
            x2 = x1 + swatch_size
            y2 = swatch_size
            
            # Rettangolo colore
            draw.rectangle([x1, y1, x2, y2], fill=color)
            
            # Testo informativo
            hex_code = rgb_to_hex(color)
            text_y = swatch_size + 20
            
            # Nome colore
            draw.text((x1 + 10, text_y), name, fill='black', font=font)
            # Valore HEX
            draw.text((x1 + 10, text_y + 25), hex_code, fill='gray', font=small_font)
            # Valore RGB
            rgb_text = f"RGB{color}"
            draw.text((x1 + 10, text_y + 45), rgb_text, fill='gray', font=small_font)
        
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