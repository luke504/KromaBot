from typing import List, Tuple, Dict
from utils.color_utils import rgb_to_hsl, rgb_to_hsv, get_hsl_analysis

class HSLAnalyzer:
    """Analizzatore HSL/HSV per i colori"""
    
    def __init__(self):
        pass
    
    def analyze_palette_hsl(self, colors: List[Tuple[int, int, int]]) -> Dict:
        """Analizza una palette di colori in termini HSL/HSV"""
        analyses = [get_hsl_analysis(color) for color in colors]
        
        # Statistiche generali
        hues = [a['hsl'][0] for a in analyses]
        saturations = [a['hsl'][1] for a in analyses]
        lightnesses = [a['hsl'][2] for a in analyses]
        
        # Calcola la media delle tonalità (con attenzione alla circolarità)
        avg_hue = self._circular_mean(hues)
        
        return {
            'colors': analyses,
            'stats': {
                'avg_hue': avg_hue,
                'avg_saturation': sum(saturations) / len(saturations),
                'avg_lightness': sum(lightnesses) / len(lightnesses),
                'hue_range': max(hues) - min(hues) if hues else 0,
                'saturation_range': max(saturations) - min(saturations),
                'lightness_range': max(lightnesses) - min(lightnesses),
            },
            'hue_categories': self._count_hue_categories(analyses),
            'palette_type': self._determine_palette_type(analyses)
        }
    
    def _circular_mean(self, angles):
        """Calcola la media di angoli (tonalità)"""
        import math
        
        sin_sum = sum(math.sin(math.radians(angle)) for angle in angles)
        cos_sum = sum(math.cos(math.radians(angle)) for angle in angles)
        
        avg_sin = sin_sum / len(angles)
        avg_cos = cos_sum / len(angles)
        
        avg_angle = math.degrees(math.atan2(avg_sin, avg_cos))
        return avg_angle % 360
    
    def _count_hue_categories(self, analyses):
        """Conta le categorie di tonalità"""
        categories = {}
        for analysis in analyses:
            cat = analysis['hue_category']
            categories[cat] = categories.get(cat, 0) + 1
        return categories
    
    def _determine_palette_type(self, analyses):
        """Determina il tipo di palette basato sulle relazioni HSL"""
        hues = [a['hsl'][0] for a in analyses]
        hues.sort()
        
        # Calcola differenze tra tonalità adiacenti
        diffs = []
        for i in range(len(hues) - 1):
            diff = (hues[i+1] - hues[i]) % 360
            diffs.append(diff)
        
        # Analizza le differenze
        avg_diff = sum(diffs) / len(diffs) if diffs else 0
        
        if len(hues) == 2:
            diff = (hues[1] - hues[0]) % 360
            if 175 <= diff <= 185:
                return "Complementare"
        
        if 110 <= avg_diff <= 130:
            return "Triadica"
        elif 85 <= avg_diff <= 95:
            return "Quadratica"
        elif 175 <= avg_diff <= 185:
            return "Complementare"
        elif avg_diff < 60:
            return "Analogica"
        
        return "Policromatica"
    
    def generate_hsl_report(self, analysis: Dict) -> str:
        """Genera un rapporto testuale dell'analisi HSL"""
        report = "🎨 *Analisi HSL/HSV della Palette*\n\n"
        
        report += "*Statistiche:*\n"
        stats = analysis['stats']
        report += f"• Tonalità media: {stats['avg_hue']:.0f}°\n"
        report += f"• Saturazione media: {stats['avg_saturation']:.0f}%\n"
        report += f"• Luminosità media: {stats['avg_lightness']:.0f}%\n"
        report += f"• Gamma tonalità: {stats['hue_range']:.0f}°\n\n"
        
        report += "*Categorie tonalità:*\n"
        for cat, count in analysis['hue_categories'].items():
            report += f"• {cat}: {count} colori\n"
        
        report += f"\n*Tipo palette:* {analysis['palette_type']}\n"
        
        return report