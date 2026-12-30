import math
from typing import Any, Dict, List, Tuple

from utils.color_utils import get_hsl_analysis, rgb_to_hsl, rgb_to_hsv
from utils.translations import DEFAULT_LANG, t


class HSLAnalyzer:
    """Analizzatore HSL/HSV per i colori"""

    def __init__(self):
        pass

    def analyze_palette_hsl(
        self,
        colors: List[Tuple[int, int, int]],
        lang: str = DEFAULT_LANG,
    ) -> Dict[str, Any]:
        """Analizza una palette di colori in termini HSL/HSV"""
        analyses = [get_hsl_analysis(color, lang=lang) for color in colors]

        if not analyses:
            return {
                'colors': [],
                'stats': {
                    'avg_hue': 0,
                    'avg_saturation': 0,
                    'avg_lightness': 0,
                    'hue_range': 0,
                    'saturation_range': 0,
                    'lightness_range': 0,
                },
                'hue_categories': {},
                'palette_type': t('palette_type_unknown', lang),
            }

        hues = [a['hsl'][0] for a in analyses]
        saturations = [a['hsl'][1] for a in analyses]
        lightnesses = [a['hsl'][2] for a in analyses]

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
            'palette_type': self._determine_palette_type(analyses, lang),
        }

    def _circular_mean(self, angles: List[float]) -> float:
        """Calcola la media di angoli (tonalità)"""
        if not angles:
            return 0.0

        sin_sum = sum(math.sin(math.radians(angle)) for angle in angles)
        cos_sum = sum(math.cos(math.radians(angle)) for angle in angles)

        avg_sin = sin_sum / len(angles)
        avg_cos = cos_sum / len(angles)

        avg_angle = math.degrees(math.atan2(avg_sin, avg_cos))
        return avg_angle % 360

    def _count_hue_categories(self, analyses: List[Dict[str, Any]]) -> Dict[str, int]:
        """Conta le categorie di tonalità"""
        categories: Dict[str, int] = {}
        for analysis in analyses:
            cat = analysis['hue_category']
            categories[cat] = categories.get(cat, 0) + 1
        return categories

    def _determine_palette_type(
        self,
        analyses: List[Dict[str, Any]],
        lang: str = DEFAULT_LANG,
    ) -> str:
        """Determina il tipo di palette basato sulle relazioni HSL (tradotto)"""
        hues = sorted(a['hsl'][0] for a in analyses)

        if len(hues) == 2:
            diff = (hues[1] - hues[0]) % 360
            if 175 <= diff <= 185:
                return t('palette_type_complementary', lang)

        diffs = [(hues[i + 1] - hues[i]) % 360 for i in range(len(hues) - 1)]
        avg_diff = sum(diffs) / len(diffs) if diffs else 0

        if 110 <= avg_diff <= 130:
            return t('palette_type_triadic', lang)
        if 85 <= avg_diff <= 95:
            return t('palette_type_tetradic', lang)
        if 175 <= avg_diff <= 185:
            return t('palette_type_complementary', lang)
        if avg_diff < 60:
            return t('palette_type_analogous', lang)

        return t('palette_type_polychromatic', lang)

    def generate_hsl_report(
        self,
        analysis: Dict[str, Any],
        lang: str = DEFAULT_LANG,
    ) -> str:
        """Genera un rapporto testuale dell'analisi HSL (tradotto)"""
        report = t('hsl_report_title', lang) + "\n\n"

        report += t('hsl_report_stats_header', lang) + "\n"
        stats = analysis['stats']
        report += t('hsl_report_avg_hue', lang, value=stats['avg_hue']) + "\n"
        report += t('hsl_report_avg_saturation', lang, value=stats['avg_saturation']) + "\n"
        report += t('hsl_report_avg_lightness', lang, value=stats['avg_lightness']) + "\n"
        report += t('hsl_report_hue_range', lang, value=stats['hue_range']) + "\n\n"

        report += t('hsl_report_categories_header', lang) + "\n"
        for cat, count in analysis['hue_categories'].items():
            report += t('hsl_report_category_item', lang, name=cat, count=count) + "\n"

        report += "\n" + t('hsl_report_palette_type', lang, type=analysis['palette_type']) + "\n"

        return report