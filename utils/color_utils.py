import colorsys
from typing import Any, Dict, List, Tuple

from utils.translations import DEFAULT_LANG, t


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Converte RGB in HEX"""
    return '#{:02x}{:02x}{:02x}'.format(*rgb)


def get_color_name(rgb: Tuple[int, int, int], lang: str = DEFAULT_LANG) -> str:
    """Stima il nome approssimativo del colore (tradotto)"""
    r, g, b = [x / 255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    if v < 0.2:
        key = 'color_black'
    elif v > 0.8 and s < 0.2:
        key = 'color_white'
    elif s < 0.2:
        key = 'color_gray'
    elif h < 0.04 or h > 0.96:
        key = 'color_red'
    elif h < 0.1:
        key = 'color_orange'
    elif h < 0.2:
        key = 'color_yellow'
    elif h < 0.4:
        key = 'color_green'
    elif h < 0.5:
        key = 'color_cyan'
    elif h < 0.7:
        key = 'color_blue'
    elif h < 0.9:
        key = 'color_purple'
    else:
        key = 'color_pink'

    return t(key, lang)


def sort_colors_by_hsv(
    colors: List[Tuple[int, int, int]],
) -> List[Tuple[int, int, int]]:
    """Ordina i colori per tonalità (HSV)"""
    hsv_colors = []
    for rgb in colors:
        r, g, b = [x / 255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        hsv_colors.append((h, s, v, rgb))

    # Ordina per tonalità, poi saturazione, poi valore
    hsv_colors.sort(key=lambda x: (x[0], x[1], x[2]))
    return [rgb for _, _, _, rgb in hsv_colors]


def get_complementary_color_rgb(
    color: Tuple[int, int, int],
) -> Tuple[int, int, int]:
    """Calcola il complementare in RGB"""
    r, g, b = color
    return (255 - r, 255 - g, 255 - b)


def rgb_to_hsl(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """Converte RGB a HSL (Hue, Saturation, Lightness)"""
    r, g, b = [x / 255.0 for x in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def rgb_to_hsv(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    """Converte RGB a HSV (Hue, Saturation, Value)"""
    r, g, b = [x / 255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360, s * 100, v * 100


def hsl_to_rgb(hsl: Tuple[float, float, float]) -> Tuple[int, int, int]:
    """Converte HSL a RGB"""
    h, s, l = hsl
    r, g, b = colorsys.hls_to_rgb(h / 360.0, l / 100.0, s / 100.0)
    return round(r * 255), round(g * 255), round(b * 255)


def hsv_to_rgb(hsv: Tuple[float, float, float]) -> Tuple[int, int, int]:
    """Converte HSV a RGB"""
    h, s, v = hsv
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s / 100.0, v / 100.0)
    return round(r * 255), round(g * 255), round(b * 255)


def format_hsl(hsl: Tuple[float, float, float]) -> str:
    """Formatta i valori HSL per la visualizzazione"""
    h, s, l = hsl
    return f"H{h:.0f}° S{s:.0f}% L{l:.0f}%"


def format_hsv(hsv: Tuple[float, float, float]) -> str:
    """Formatta i valori HSV per la visualizzazione"""
    h, s, v = hsv
    return f"H{h:.0f}° S{s:.0f}% V{v:.0f}%"


def sort_colors_by_hue(
    colors: List[Tuple[int, int, int]],
) -> List[Tuple[int, int, int]]:
    """Ordina i colori per tonalità (hue)"""
    colors_with_hue = [(rgb_to_hsl(color)[0], color) for color in colors]
    colors_with_hue.sort(key=lambda x: x[0])
    return [color for _, color in colors_with_hue]


def _get_hue_category(h: float, lang: str = DEFAULT_LANG) -> str:
    """Restituisce la categoria di tonalità (tradotta)"""
    if h < 15 or h >= 345:
        key = 'hue_red'
    elif h < 45:
        key = 'hue_orange'
    elif h < 75:
        key = 'hue_yellow'
    elif h < 150:
        key = 'hue_green'
    elif h < 195:
        key = 'hue_cyan'
    elif h < 255:
        key = 'hue_blue'
    elif h < 285:
        key = 'hue_purple'
    else:
        key = 'hue_magenta'
    return t(key, lang)


def get_hsl_analysis(
    color: Tuple[int, int, int],
    lang: str = DEFAULT_LANG,
) -> Dict[str, Any]:
    """Restituisce l'analisi completa HSL di un colore"""
    hsl = rgb_to_hsl(color)
    hsv = rgb_to_hsv(color)

    # Categoria di saturazione
    s_hsl = hsl[1]
    if s_hsl < 30:
        s_key = 'saturation_low'
    elif s_hsl < 70:
        s_key = 'saturation_medium'
    else:
        s_key = 'saturation_high'

    # Categoria di luminosità
    l_hsl = hsl[2]
    if l_hsl < 30:
        l_key = 'lightness_dark'
    elif l_hsl < 70:
        l_key = 'lightness_normal'
    else:
        l_key = 'lightness_light'

    return {
        'rgb': color,
        'hex': rgb_to_hex(color),
        'hsl': hsl,
        'hsv': hsv,
        'hsl_formatted': format_hsl(hsl),
        'hsv_formatted': format_hsv(hsv),
        'saturation_category': t(s_key, lang),
        'lightness_category': t(l_key, lang),
        'hue_category': _get_hue_category(hsl[0], lang),
    }


def get_luminance(rgb: Tuple[int, int, int]) -> float:
    """
    Calcola la luminanza relativa secondo WCAG 2.1
    Formula: https://www.w3.org/TR/WCAG21/#dfn-relative-luminance
    """
    r, g, b = [x / 255.0 for x in rgb]

    r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
    g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
    b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4

    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def get_contrast_ratio(
    color1: Tuple[int, int, int],
    color2: Tuple[int, int, int],
) -> float:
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
    background: Tuple[int, int, int],
) -> Dict[str, Any]:
    """
    Verifica la conformità WCAG per una combinazione testo/sfondo
    """
    ratio = get_contrast_ratio(foreground, background)

    return {
        'ratio': round(ratio, 2),
        'aa_normal': ratio >= 4.5,
        'aa_large': ratio >= 3.0,
        'aaa_normal': ratio >= 7.0,
        'aaa_large': ratio >= 4.5,
        'pass_rate': sum([
            ratio >= 4.5,
            ratio >= 3.0,
            ratio >= 7.0,
            ratio >= 4.5,
        ]) / 4,
    }