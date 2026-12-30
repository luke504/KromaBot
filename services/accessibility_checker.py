import logging
from itertools import combinations
from typing import Any, Dict, List, Tuple

from utils.color_utils import check_wcag_compliance, rgb_to_hex
from utils.translations import DEFAULT_LANG, t

logger = logging.getLogger(__name__)


class AccessibilityChecker:
    """Servizio per verifica accessibilità WCAG delle palette"""

    def analyze_palette_accessibility(
        self,
        colors: List[Tuple[int, int, int]],
    ) -> Dict[str, Any]:
        """
        Analizza tutte le combinazioni di colori nella palette per accessibilità

        Returns:
            Dict con:
            - best_pairs: coppie migliori per testo/sfondo
            - worst_pairs: coppie peggiori da evitare
            - all_combinations: analisi completa di tutte le coppie
            - recommendations: suggerimenti pratici
        """
        if len(colors) < 2:
            logger.warning(
                "Palette con meno di 2 colori, impossibile analizzare accessibilità"
            )
            return {
                'error': 'error_min_colors',  # chiave di traduzione
                'best_pairs': [],
                'worst_pairs': [],
                'all_combinations': [],
                'recommendations': [],
                'total_combinations': 0,
                'accessible_pairs': 0,
            }

        # Analizza tutte le combinazioni
        all_combinations: List[Dict[str, Any]] = []
        for color1, color2 in combinations(colors, 2):
            # Testa entrambe le direzioni (color1 su color2 e viceversa)
            for fg, bg in [(color1, color2), (color2, color1)]:
                compliance = check_wcag_compliance(fg, bg)
                all_combinations.append({
                    'foreground': rgb_to_hex(fg),
                    'background': rgb_to_hex(bg),
                    'compliance': compliance,
                })

        # Ordina per ratio di contrasto
        all_combinations.sort(
            key=lambda x: x['compliance']['ratio'],
            reverse=True,
        )

        # Estrai top 3 e bottom 3
        best_pairs = all_combinations[:3]
        worst_pairs = all_combinations[-3:]

        # Genera raccomandazioni
        recommendations = self._generate_recommendations(all_combinations)

        return {
            'best_pairs': best_pairs,
            'worst_pairs': worst_pairs,
            'all_combinations': all_combinations,
            'recommendations': recommendations,
            'total_combinations': len(all_combinations),
            'accessible_pairs': sum(
                1 for c in all_combinations
                if c['compliance']['aa_normal']
            ),
        }

    def _generate_recommendations(
        self,
        combinations: List[Dict[str, Any]],
        lang: str = DEFAULT_LANG,
    ) -> List[str]:
        """Genera raccomandazioni pratiche basate sull'analisi"""
        recommendations: List[str] = []

        total = len(combinations)
        if total == 0:
            recommendations.append(t('accessibility_rec_no_combinations', lang))
            return recommendations

        aa_normal_count = sum(
            1 for c in combinations
            if c['compliance']['aa_normal']
        )

        accessibility_rate = (aa_normal_count / total) * 100

        if accessibility_rate >= 70:
            recommendations.append(
                t(
                    'accessibility_rec_excellent', lang,
                    accessible=aa_normal_count, total=total,
                )
            )
        elif accessibility_rate >= 40:
            recommendations.append(
                t(
                    'accessibility_rec_moderate', lang,
                    accessible=aa_normal_count, total=total,
                )
            )
        else:
            recommendations.append(
                t(
                    'accessibility_rec_poor', lang,
                    accessible=aa_normal_count, total=total,
                )
            )

        if combinations:
            best = combinations[0]
            recommendations.append(
                t(
                    'accessibility_rec_best', lang,
                    fg=best['foreground'],
                    bg=best['background'],
                    ratio=best['compliance']['ratio'],
                )
            )

        return recommendations

    def format_accessibility_report(
        self,
        analysis: Dict[str, Any],
        lang: str = DEFAULT_LANG,
    ) -> str:
        """Formatta l'analisi in un report leggibile per Telegram"""
        if 'error' in analysis:
            # 'error' è una chiave di traduzione (es. 'error_min_colors')
            return t(analysis['error'], lang)

        lines = [
            t('accessibility_title', lang),
            t(
                'accessibility_report_combinations', lang,
                total=analysis.get('total_combinations', 0),
            ),
            t(
                'accessibility_report_accessible', lang,
                accessible=analysis.get('accessible_pairs', 0),
            ),
            "",
            t('accessibility_report_best_header', lang),
        ]

        for i, pair in enumerate(analysis.get('best_pairs', []), 1):
            ratio = pair['compliance']['ratio']
            fg = pair['foreground']
            bg = pair['background']

            # Badge conformità (non tradotti: sono sigle tecniche)
            badges = []
            if pair['compliance'].get('aaa_normal'):
                badges.append("AAA✓")
            elif pair['compliance'].get('aa_normal'):
                badges.append("AA✓")
            elif pair['compliance'].get('aa_large'):
                badges.append("AA-large✓")

            badge_str = " " + " ".join(badges) if badges else ""

            lines.append(
                t(
                    'accessibility_report_pair', lang,
                    index=i, fg=fg, bg=bg, ratio=ratio,
                ) + badge_str
            )

        lines.append("")
        lines.append(t('accessibility_report_recommendations_header', lang))
        for rec in analysis.get('recommendations', []):
            lines.append(rec)

        return "\n".join(lines)