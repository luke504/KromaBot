from PIL import Image
import numpy as np
from typing import Tuple

def resize_image(image: Image.Image, max_size: Tuple[int, int]) -> Image.Image:
    """Ridimensiona l'immagine mantenendo le proporzioni"""
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    return image

def image_to_array(image: Image.Image) -> np.ndarray:
    """Converte un'immagine PIL in array numpy"""
    if image.mode == 'RGBA':
        # Rimuove canale alpha
        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[3])
        image = rgb_image
    
    return np.array(image)

def prepare_image_for_processing(image: Image.Image, max_size: Tuple[int, int]) -> np.ndarray:
    """Prepara l'immagine per l'elaborazione"""
    image = resize_image(image, max_size)
    pixels = image_to_array(image)
    return pixels.reshape(-1, 3)