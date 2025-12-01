import colorsys
from typing import Tuple, List

def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Converte RGB in HEX"""
    return '#{:02x}{:02x}{:02x}'.format(*rgb)

def get_color_name(rgb: Tuple[int, int, int]) -> str:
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

def sort_colors_by_hsv(colors: List[Tuple[int, int, int]]) -> List[Tuple[int, int, int]]:
    """Ordina i colori per tonalità (HSV)"""
    hsv_colors = []
    for rgb in colors:
        r, g, b = [x/255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        hsv_colors.append((h, s, v, rgb))
    
    # Ordina per tonalità, poi saturazione, poi valore
    hsv_colors.sort(key=lambda x: (x[0], x[1], x[2]))
    return [rgb for _, _, _, rgb in hsv_colors]

def get_complementary_color_rgb(color):
    """Calcola il complementare in RGB"""
    r, g, b = color
    
    # Trova il colore complementare
    # Formula: C_complement = (255-R, 255-G, 255-B)
    complement = (255 - r, 255 - g, 255 - b)
    
    return complement