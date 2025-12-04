import numpy as np
from PIL import Image
from typing import Tuple, List
from skimage.color import lab2rgb, rgb2lab

def get_complementary_color_rgb(rgb_color: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Calcola il colore complementare in RGB"""
    r, g, b = rgb_color
    
    # Calcola il complementare
    comp_r = 255 - r
    comp_g = 255 - g
    comp_b = 255 - b
    
    return (int(comp_r), int(comp_g), int(comp_b))

def lab_to_rgb(lab_color: np.ndarray) -> Tuple[int, int, int]:
    """Converte da LAB a RGB"""
    # Assicurati che lab_color sia nel formato corretto
    lab_color = np.array([lab_color], dtype=np.float64).reshape(1, 1, 3)
    
    # Converti LAB a RGB
    rgb = lab2rgb(lab_color)[0, 0]
    
    # Converti a valori interi 0-255
    rgb_int = tuple(int(round(val * 255)) for val in rgb)
    
    return rgb_int

def prepare_image_for_processing(image: Image.Image, max_size: Tuple[int, int]) -> np.ndarray:
    """Prepara l'immagine per l'elaborazione"""
    # Ridimensiona l'immagine
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    # Converte in RGB se necessario
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Converti in array numpy
    pixels = np.array(image)
    
    return pixels

import colorsys

