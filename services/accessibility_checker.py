import logging
from typing import List, Tuple, Dict
from itertools import combinations

from utils.color_utils import rgb_to_hex, check_wcag_compliance

logger = logging.getLogger(__name__)


class AccessibilityChecker:
    """Servizio per verifica accessibilità WCAG delle palette"""
    
    def analyze_palette_accessibility(
        self, 
        colors: List[Tuple[int, int, int]]
    ) -> Dict[str, any]:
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
            logger.warning("Palette con meno di 2 colori, impossibile analizzare accessibilità")
            return {
                'error': 'Almeno 2 colori richiesti',
                'best_pairs': [],
                'worst_pairs': [],
                'recommendations': []
            }
        
        # Analizza tutte le combinazioni
        all_combinations = []
        for color1, color2 in combinations(colors, 2):
            # Testa entrambe le direzioni (color1 su color2 e viceversa)
            for fg, bg in [(color1, color2), (color2, color1)]:
                compliance = check_wcag_compliance(fg, bg)
                all_combinations.append({
                    'foreground': rgb_to_hex(fg),
                    'background': rgb_to_hex(bg),
                    'compliance': compliance
                })
        
        # Ordina per ratio di contrasto
        all_combinations.sort(
            key=lambda x: x['compliance']['ratio'], 
            reverse=True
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
            )
        }
    
    def _generate_recommendations(
        self, 
        combinations: List[Dict]
    ) -> List[str]:
        """Genera raccomandazioni pratiche basate sull'analisi"""
        recommendations = []
        
        # Conta coppie accessibili
        aa_normal_count = sum(
            1 for c in combinations 
            if c['compliance']['aa_normal']
        )
        total = len(combinations)
        
        if total == 0:
            return ["Nessuna combinazione analizzabile"]
        
        accessibility_rate = (aa_normal_count / total) * 100
        
        if accessibility_rate >= 70:
            recommendations.append(
                "✅ Ottima palette per accessibilità! "
                f"{aa_normal_count}/{total} combinazioni superano WCAG AA."
            )
        elif accessibility_rate >= 40:
            recommendations.append(
                "⚠️ Palette moderatamente accessibile. "
                f"{aa_normal_count}/{total} combinazioni WCAG AA compliant."
            )
        else:
            recommendations.append(
                "❌ Palette con problemi di accessibilità. "
                f"Solo {aa_normal_count}/{total} combinazioni WCAG AA."
            )
        
        # Suggerimento specifico basato sulla migliore coppia
        if combinations:
            best = combinations[0]
            recommendations.append(
                f"💡 Migliore combinazione: testo {best['foreground']} "
                f"su sfondo {best['background']} "
                f"(rapporto {best['compliance']['ratio']}:1)"
            )
        
        return recommendations
    
    def format_accessibility_report(
        self, 
        analysis: Dict[str, any]
    ) -> str:
        """Formatta l'analisi in un report leggibile per Telegram"""
        if 'error' in analysis:
            return f"❌ {analysis['error']}"
        
        lines = [
            "♿ *Analisi Accessibilità WCAG*\n",
            f"Combinazioni analizzate: {analysis['total_combinations']}",
            f"Coppie accessibili (AA): {analysis['accessible_pairs']}\n",
            "*🏆 Migliori Combinazioni:*"
        ]
        
        for i, pair in enumerate(analysis['best_pairs'], 1):
            ratio = pair['compliance']['ratio']
            fg = pair['foreground']
            bg = pair['background']
            
            # Badge conformità
            badges = []
            if pair['compliance']['aaa_normal']:
                badges.append("AAA✓")
            elif pair['compliance']['aa_normal']:
                badges.append("AA✓")
            elif pair['compliance']['aa_large']:
                badges.append("AA-large✓")
            
            badge_str = " " + " ".join(badges) if badges else ""
            
            lines.append(
                f"{i}. `{fg}` su `{bg}` - {ratio}:1{badge_str}"
            )
        
        lines.append("\n*Raccomandazioni:*")
        for rec in analysis['recommendations']:
            lines.append(rec)
        
        return "\n".join(lines)