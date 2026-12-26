import colorsys
from typing import Dict, Tuple, List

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

def rgb_to_hsl(rgb):
    """Converte RGB a HSL (Hue, Saturation, Lightness)"""
    r, g, b = [x/255.0 for x in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100

def rgb_to_hsv(rgb):
    """Converte RGB a HSV (Hue, Saturation, Value)"""
    r, g, b = [x/255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360, s * 100, v * 100

def hsl_to_rgb(hsl):
    """Converte HSL a RGB"""
    h, s, l = hsl
    r, g, b = colorsys.hls_to_rgb(h/360.0, l/100.0, s/100.0)
    return int(r * 255), int(g * 255), int(b * 255)

def hsv_to_rgb(hsv):
    """Converte HSV a RGB"""
    h, s, v = hsv
    r, g, b = colorsys.hsv_to_rgb(h/360.0, s/100.0, v/100.0)
    return int(r * 255), int(g * 255), int(b * 255)

def format_hsl(hsl):
    """Formatta i valori HSL per la visualizzazione"""
    h, s, l = hsl
    return f"H{h:.0f}° S{s:.0f}% L{l:.0f}%"

def format_hsv(hsv):
    """Formatta i valori HSV per la visualizzazione"""
    h, s, v = hsv
    return f"H{h:.0f}° S{s:.0f}% V{v:.0f}%"

def sort_colors_by_hue(colors):
    """Ordina i colori per tonalità (hue)"""
    colors_with_hue = [(rgb_to_hsl(color)[0], color) for color in colors]
    colors_with_hue.sort(key=lambda x: x[0])
    return [color for _, color in colors_with_hue]

def get_hsl_analysis(color):
    """Restituisce l'analisi completa HSL di un colore"""
    hsl = rgb_to_hsl(color)
    hsv = rgb_to_hsv(color)
    
    # Determina la categoria di saturazione
    s_hsl = hsl[1]
    s_category = "Bassa" if s_hsl < 30 else ("Media" if s_hsl < 70 else "Alta")
    
    # Determina la categoria di luminosità
    l_hsl = hsl[2]
    l_category = "Scuro" if l_hsl < 30 else ("Normale" if l_hsl < 70 else "Chiaro")
    
    # Categoria di tonalità
    h = hsl[0]
    if h < 15 or h >= 345:
        hue_category = "Rosso"
    elif h < 45:
        hue_category = "Arancione"
    elif h < 75:
        hue_category = "Giallo"
    elif h < 150:
        hue_category = "Verde"
    elif h < 195:
        hue_category = "Ciano"
    elif h < 255:
        hue_category = "Blu"
    elif h < 285:
        hue_category = "Viola"
    else:
        hue_category = "Magenta"
    
    return {
        'rgb': color,
        'hex': rgb_to_hex(color),
        'hsl': hsl,
        'hsv': hsv,
        'hsl_formatted': format_hsl(hsl),
        'hsv_formatted': format_hsv(hsv),
        'saturation_category': s_category,
        'lightness_category': l_category,
        'hue_category': hue_category
    }

def get_luminance(rgb: Tuple[int, int, int]) -> float:
    """
    Calcola la luminanza relativa secondo WCAG 2.1
    Formula: https://www.w3.org/TR/WCAG21/#dfn-relative-luminance
    """
    r, g, b = [x / 255.0 for x in rgb]
    
    # Applica gamma correction
    r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
    g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
    b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4
    
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def get_contrast_ratio(color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
    """
    Calcola il rapporto di contrasto tra due colori secondo WCAG 2.1
    Restituisce valore tra 1:1 (nessun contrasto) e 21:1 (massimo contrasto)
    """
    l1 = get_luminance(color1)
    l2 = get_luminance(color2)
    
    lighter = max(l1, l2)
    darker = min(l1, l2)
    
    return (lighter + 0.05) / (darker + 0.05)


def check_wcag_compliance(
    foreground: Tuple[int, int, int], 
    background: Tuple[int, int, int]
) -> Dict[str, any]:
    """
    Verifica la conformità WCAG per una combinazione testo/sfondo
    
    Returns:
        Dict con:
        - ratio: rapporto di contrasto
        - aa_normal: bool (minimo 4.5:1)
        - aa_large: bool (minimo 3:1 per testo grande >=18pt o >=14pt bold)
        - aaa_normal: bool (minimo 7:1)
        - aaa_large: bool (minimo 4.5:1 per testo grande)
    """
    ratio = get_contrast_ratio(foreground, background)
    
    return {
        'ratio': round(ratio, 2),
        'aa_normal': ratio >= 4.5,
        'aa_large': ratio >= 3.0,
        'aaa_normal': ratio >= 7.0,
        'aaa_large': ratio >= 4.5,
        'pass_rate': sum([
            ratio >= 4.5,  # AA normal
            ratio >= 3.0,  # AA large
            ratio >= 7.0,  # AAA normal
            ratio >= 4.5   # AAA large
        ]) / 4  # Percentuale di test superati
    }