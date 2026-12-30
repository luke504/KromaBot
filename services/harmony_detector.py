import logging
from itertools import combinations
from typing import Any, Dict, List, Optional, Tuple

from utils.color_utils import rgb_to_hsl
from utils.translations import DEFAULT_LANG, t

logger = logging.getLogger(__name__)


class HarmonyDetector:
    """Servizio per identificare armonie cromatiche nella palette"""

    # Definizioni delle armonie con tolleranza angolare.
    # I nomi/descrizioni sono chiavi di traduzione (vedi translations.py).
    HARMONY_DEFINITIONS = {
        'complementary': {
            'name_key': 'harmony_complementary_name',
            'desc_key': 'harmony_complementary_desc',
            'angles': [180],
            'tolerance': 15,
        },
        'analogous': {
            'name_key': 'harmony_analogous_name',
            'desc_key': 'harmony_analogous_desc',
            'angles': [30, 60],
            'tolerance': 10,
        },
        'triadic': {
            'name_key': 'harmony_triadic_name',
            'desc_key': 'harmony_triadic_desc',
            'angles': [120, 240],
            'tolerance': 15,
        },
        'tetradic': {
            'name_key': 'harmony_tetradic_name',
            'desc_key': 'harmony_tetradic_desc',
            'angles': [90, 180, 270],
            'tolerance': 20,
        },
        'split_complementary': {
            'name_key': 'harmony_split_complementary_name',
            'desc_key': 'harmony_split_complementary_desc',
            'angles': [150, 210],
            'tolerance': 20,
        },
        'monochromatic': {
            'name_key': 'harmony_monochromatic_name',
            'desc_key': 'harmony_monochromatic_desc',
            'angles': [0],
            'tolerance': 10,
        },
    }

    # ------------------------------------------------------------------
    # Rilevamento
    # ------------------------------------------------------------------
    def detect_harmony(
        self,
        colors: List[Tuple[int, int, int]],
        lang: str = DEFAULT_LANG,
    ) -> Dict[str, Any]:
        """
        Identifica il tipo di armonia presente nella palette

        Returns:
            Dict con:
            - primary_harmony: armonia principale rilevata
            - confidence: livello di confidenza (0-100)
            - all_harmonies: tutte le armonie rilevate con score
            - hue_distribution: distribuzione delle tonalità
        """
        if len(colors) < 2:
            return {
                'primary_harmony': None,
                'confidence': 0,
                'all_harmonies': [],
                'hue_distribution': [],
                'num_colors': len(colors),
            }

        # Estrai hue da tutti i colori
        hues: List[float] = []
        for color in colors:
            hsl = rgb_to_hsl(color)
            hues.append(hsl[0])

        # Calcola differenze angolari tra tutte le coppie
        angle_differences = self._calculate_angle_differences(hues)

        # Score ogni tipo di armonia
        harmony_scores: Dict[str, Dict[str, Any]] = {}
        for harmony_type, definition in self.HARMONY_DEFINITIONS.items():
            score = self._score_harmony(
                angle_differences,
                definition['angles'],
                definition['tolerance'],
            )
            harmony_scores[harmony_type] = {
                'score': score,
                'name': t(definition['name_key'], lang),
                'description': t(definition['desc_key'], lang),
            }

        # Ordina per score
        sorted_harmonies = sorted(
            harmony_scores.items(),
            key=lambda x: x[1]['score'],
            reverse=True,
        )

        primary_type, primary_data = sorted_harmonies[0]

        return {
            'primary_harmony': {
                'type': primary_type,
                'name': primary_data['name'],
                'description': primary_data['description'],
                'confidence': primary_data['score'],
            },
            'all_harmonies': [
                {
                    'type': h_type,
                    'name': h_data['name'],
                    'description': h_data['description'],
                    'confidence': h_data['score'],
                }
                for h_type, h_data in sorted_harmonies
            ],
            'hue_distribution': hues,
            'num_colors': len(colors),
        }

    def _calculate_angle_differences(self, hues: List[float]) -> List[float]:
        """Calcola tutte le differenze angolari tra coppie di hue"""
        differences: List[float] = []
        for h1, h2 in combinations(hues, 2):
            diff = abs(h1 - h2)
            if diff > 180:
                diff = 360 - diff
            differences.append(diff)
        return differences

    def _score_harmony(
        self,
        angle_differences: List[float],
        target_angles: List[float],
        tolerance: int,
    ) -> int:
        """
        Calcola uno score (0-100) per quanto bene le differenze angolari
        corrispondono all'armonia target
        """
        if not angle_differences:
            return 0

        # Caso speciale: monocromatica
        if target_angles == [0]:
            small_diffs = sum(1 for d in angle_differences if d <= tolerance)
            return int((small_diffs / len(angle_differences)) * 100)

        matches = 0
        for diff in angle_differences:
            for target in target_angles:
                if abs(diff - target) <= tolerance:
                    matches += 1
                    break

        score = (matches / len(angle_differences)) * 100
        return int(score)

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------
    def format_harmony_report(
        self,
        analysis: Dict[str, Any],
        lang: str = DEFAULT_LANG,
    ) -> str:
        """Formatta l'analisi in un report leggibile per Telegram"""
        primary: Optional[Dict[str, Any]] = analysis.get('primary_harmony')
        if not primary:
            return t('harmony_error_min_colors', lang)

        lines = [
            t('harmony_title', lang),
            t(
                'harmony_report_primary',
                lang,
                name=primary['name'],
            ),
            primary['description'],
            t(
                'harmony_report_confidence',
                lang,
                confidence=primary['confidence'],
            ),
            "",
            t('harmony_report_others_header', lang),
        ]

        # Mostra top 3 armonie (escludendo la principale)
        for harmony in analysis.get('all_harmonies', [])[1:4]:
            if harmony['confidence'] > 0:
                lines.append(
                    t(
                        'harmony_report_other_item',
                        lang,
                        name=harmony['name'],
                        confidence=harmony['confidence'],
                    )
                )

        lines.append("")
        lines.append(t('harmony_report_usage_header', lang))
        lines.append(self._get_usage_tips(primary['type'], lang))

        return "\n".join(lines)

    def _get_usage_tips(
        self,
        harmony_type: str,
        lang: str = DEFAULT_LANG,
    ) -> str:
        """Restituisce consigli pratici per l'uso dell'armonia (tradotti)"""
        key_map = {
            'complementary': 'harmony_tips_complementary',
            'analogous': 'harmony_tips_analogous',
            'triadic': 'harmony_tips_triadic',
            'tetradic': 'harmony_tips_tetradic',
            'split_complementary': 'harmony_tips_split_complementary',
            'monochromatic': 'harmony_tips_monochromatic',
        }
        key = key_map.get(harmony_type, 'harmony_tips_default')
        return t(key, lang)