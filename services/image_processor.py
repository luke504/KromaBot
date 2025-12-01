from PIL import Image, ImageOps, ImageFilter
import io
import numpy as np
from typing import Tuple, Optional, List
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Servizio per l'elaborazione e preparazione delle immagini"""
    
    def __init__(self, max_image_size: Tuple[int, int] = (1000, 1000)):
        self.max_image_size = max_image_size
        self.supported_formats = ['JPEG', 'PNG', 'WEBP', 'BMP', 'GIF']
    
    async def download_image(self, photo_file) -> io.BytesIO:
        """Scarica l'immagine da Telegram e la converte in BytesIO"""
        photo_bytes = io.BytesIO()
        await photo_file.download_to_memory(photo_bytes)
        photo_bytes.seek(0)
        return photo_bytes
    
    def validate_image(self, image_bytes: io.BytesIO) -> bool:
        """Valida se il file è un'immagine supportata"""
        try:
            with Image.open(image_bytes) as img:
                # Verifica il formato
                if img.format not in self.supported_formats:
                    logger.warning(f"Formato non supportato: {img.format}")
                    return False
                
                # Verifica dimensioni minime
                if img.width < 10 or img.height < 10:
                    logger.warning(f"Immagine troppo piccola: {img.width}x{img.height}")
                    return False
                
                image_bytes.seek(0)
                return True
        except Exception as e:
            logger.error(f"Errore validazione immagine: {e}")
            return False
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocessa l'immagine per l'estrazione dei colori"""
        # Ridimensiona se necessario
        image = self._resize_image(image)
        
        # Converti in RGB se necessario
        if image.mode != 'RGB':
            image = self._convert_to_rgb(image)
        
        # Applica leggero sharpening per migliorare i colori
        image = self._enhance_image(image)
        
        return image
    
    def _resize_image(self, image: Image.Image) -> Image.Image:
        """Ridimensiona l'immagine mantenendo le proporzioni"""
        if image.width > self.max_image_size[0] or image.height > self.max_image_size[1]:
            image.thumbnail(self.max_image_size, Image.Resampling.LANCZOS)
            logger.info(f"Immagine ridimensionata a: {image.size}")
        return image
    
    def _convert_to_rgb(self, image: Image.Image) -> Image.Image:
        """Converte l'immagine in formato RGB"""
        original_mode = image.mode
        
        if image.mode == 'RGBA':
            # Crea uno sfondo bianco per le immagini trasparenti
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[3])
            logger.info(f"Convertito da {original_mode} a RGB (con sfondo bianco)")
            return rgb_image
        elif image.mode == 'P' and 'transparency' in image.info:
            # Converti immagini palette con trasparenza
            image = image.convert('RGBA')
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[3])
            logger.info(f"Convertito da {original_mode} a RGB")
            return rgb_image
        else:
            # Conversione standard
            converted = image.convert('RGB')
            logger.info(f"Convertito da {original_mode} a RGB")
            return converted
    
    def _enhance_image(self, image: Image.Image) -> Image.Image:
        """Migliora l'immagine per una migliore estrazione dei colori"""
        # Leggero aumento di saturazione e contrasto
        from PIL import ImageEnhance
        
        # Aumenta leggermente la saturazione
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(1.1)
        
        # Aumenta leggermente il contrasto
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.05)
        
        # Leggero sharpening
        image = image.filter(ImageFilter.UnsharpMask(radius=1, percent=50, threshold=0))
        
        return image
    
    def get_image_stats(self, image: Image.Image) -> dict:
        """Restituisce statistiche sull'immagine"""
        return {
            'dimensions': image.size,
            'mode': image.mode,
            'format': image.format if hasattr(image, 'format') else 'Unknown',
            'aspect_ratio': image.width / image.height,
            'total_pixels': image.width * image.height
        }
    
    def extract_thumbnail(self, image: Image.Image, size: Tuple[int, int] = (100, 100)) -> Image.Image:
        """Crea una thumbnail dell'immagine"""
        return image.copy().thumbnail(size, Image.Resampling.LANCZOS)
    
    def analyze_color_distribution(self, image: Image.Image) -> dict:
        """Analizza la distribuzione dei colori nell'immagine"""
        # Converte in array numpy
        pixels = np.array(image)
        pixels = pixels.reshape(-1, 3)
        
        # Calcola statistiche di base
        mean_color = np.mean(pixels, axis=0).astype(int)
        std_color = np.std(pixels, axis=0).astype(int)
        
        # Calcola la varianza dei colori (indice di quanto l'immagine è variegata)
        color_variance = np.mean(std_color)
        
        # Identifica se l'immagine è prevalentemente scura/chiara
        brightness = np.mean(pixels) / 255.0
        
        return {
            'mean_color': tuple(mean_color.tolist()),
            'color_std': tuple(std_color.tolist()),
            'color_variance': float(color_variance),
            'brightness': float(brightness),
            'is_dark': brightness < 0.4,
            'is_light': brightness > 0.6,
            'is_colorful': color_variance > 30  # Soglia empirica
        }