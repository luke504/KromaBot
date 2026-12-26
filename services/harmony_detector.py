import logging
from typing import List, Tuple, Dict
import math

from utils.color_utils import rgb_to_hsl

logger = logging.getLogger(__name__)


class HarmonyDetector:
    """Servizio per identificare armonie cromatiche nella palette"""
    
    # Definizioni delle armonie con tolleranza angolare
    HARMONY_DEFINITIONS = {
        'complementary': {
            'name': 'Complementare',
            'description': 'Colori opposti sulla ruota (180°)',
            'angles': [180],
            'tolerance': 15
        },
        'analogous': {
            'name': 'Analoga',
            'description': 'Colori adiacenti (30°)',
            'angles': [30, 60],
            'tolerance': 10
        },
        'triadic': {
            'name': 'Triadica',
            'description': 'Tre colori equidistanti (120°)',
            'angles': [120, 240],
            'tolerance': 15
        },
        'tetradic': {
            'name': 'Tetradica (Rettangolare)',
            'description': 'Quattro colori a coppie complementari',
            'angles': [90, 180, 270],
            'tolerance': 20
        },
        'split_complementary': {
            'name': 'Split-Complementare',
            'description': 'Un colore + due adiacenti al complementare',
            'angles': [150, 210],
            'tolerance': 20
        },
        'monochromatic': {
            'name': 'Monocromatica',
            'description': 'Stessa tonalità, diverse saturazioni/luminosità',
            'angles': [0],
            'tolerance': 10
        }
    }
    
    def detect_harmony(
        self, 
        colors: List[Tuple[int, int, int]]
    ) -> Dict[str, any]:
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
                'hue_distribution': []
            }
        
        # Estrai hue da tutti i colori
        hues = []
        for color in colors:
            hsl = rgb_to_hsl(color)
            hue = hsl[0]
            hues.append(hue)
        
        # Calcola differenze angolari tra tutte le coppie
        angle_differences = self._calculate_angle_differences(hues)
        
        # Score ogni tipo di armonia
        harmony_scores = {}
        for harmony_type, definition in self.HARMONY_DEFINITIONS.items():
            score = self._score_harmony(
                angle_differences, 
                definition['angles'],
                definition['tolerance']
            )
            harmony_scores[harmony_type] = {
                'score': score,
                'name': definition['name'],
                'description': definition['description']
            }
        
        # Ordina per score
        sorted_harmonies = sorted(
            harmony_scores.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        )
        
        # Identifica armonia principale
        primary_type, primary_data = sorted_harmonies[0]
        
        return {
            'primary_harmony': {
                'type': primary_type,
                'name': primary_data['name'],
                'description': primary_data['description'],
                'confidence': primary_data['score']
            },
            'all_harmonies': [
                {
                    'type': h_type,
                    'name': h_data['name'],
                    'description': h_data['description'],
                    'confidence': h_data['score']
                }
                for h_type, h_data in sorted_harmonies
            ],
            'hue_distribution': hues,
            'num_colors': len(colors)
        }
    
    def _calculate_angle_differences(
        self, 
        hues: List[float]
    ) -> List[float]:
        """Calcola tutte le differenze angolari tra coppie di hue"""
        from itertools import combinations
        
        differences = []
        for h1, h2 in combinations(hues, 2):
            diff = abs(h1 - h2)
            # Normalizza a 0-180 (distanza più corta sulla ruota)
            if diff > 180:
                diff = 360 - diff
            differences.append(diff)
        
        return differences
    
    def _score_harmony(
        self, 
        angle_differences: List[float],
        target_angles: List[float],
        tolerance: int
    ) -> int:
        """
        Calcola uno score (0-100) per quanto bene le differenze angolari
        corrispondono all'armonia target
        """
        if not angle_differences:
            return 0
        
        # Special case: monocromatica
        if target_angles == [0]:
            # Score alto se tutte le differenze sono piccole
            small_diffs = sum(1 for d in angle_differences if d <= tolerance)
            return int((small_diffs / len(angle_differences)) * 100)
        
        # Conta quante differenze corrispondono agli angoli target
        matches = 0
        for diff in angle_differences:
            for target in target_angles:
                if abs(diff - target) <= tolerance:
                    matches += 1
                    break
        
        # Score basato su percentuale di match
        score = (matches / len(angle_differences)) * 100
        
        return int(score)
    
    def format_harmony_report(
        self, 
        analysis: Dict[str, any]
    ) -> str:
        """Formatta l'analisi in un report leggibile per Telegram"""
        if not analysis['primary_harmony']:
            return "❌ Palette con meno di 2 colori, impossibile rilevare armonie"
        
        primary = analysis['primary_harmony']
        
        lines = [
            "🎨 *Analisi Armonia Cromatica*\n",
            f"*Armonia Principale:* {primary['name']}",
            f"{primary['description']}",
            f"Confidenza: {primary['confidence']}%\n",
            "*Altre Armonie Rilevate:*"
        ]
        
        # Mostra top 3 armonie
        for harmony in analysis['all_harmonies'][1:4]:
            if harmony['confidence'] > 0:
                lines.append(
                    f"• {harmony['name']}: {harmony['confidence']}%"
                )
        
        # Aggiungi spiegazione pratica
        lines.append(f"\n*Come usare questa armonia:*")
        lines.append(self._get_usage_tips(primary['type']))
        
        return "\n".join(lines)
    
    def _get_usage_tips(self, harmony_type: str) -> str:
        """Restituisce consigli pratici per l'uso dell'armonia"""
        tips = {
            'complementary': (
                "Usa un colore come dominante e l'altro come accento. "
                "Perfetto per call-to-action e elementi che devono risaltare."
            ),
            'analogous': (
                "Crea atmosfere calme e armoniose. "
                "Ideale per sfondi, gradienti e design minimalisti."
            ),
            'triadic': (
                "Offre varietà mantenendo equilibrio. "
                "Usa un colore dominante e gli altri due come accenti."
            ),
            'tetradic': (
                "Ricca e vibrante. Richiede attenzione all'equilibrio. "
                "Scegli un colore dominante e usa gli altri con parsimonia."
            ),
            'split_complementary': (
                "Alto contrasto ma meno aggressivo del complementare. "
                "Ottimo per design moderni e dinamici."
            ),
            'monochromatic': (
                "Elegante e coesa. "
                "Perfetta per interfacce pulite e brand identity forte."
            )
        }
        
        return tips.get(harmony_type, "Sperimenta con diverse proporzioni!")