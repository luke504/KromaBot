import json
import logging
from typing import List, Tuple, Dict
from pathlib import Path

from utils.color_utils import rgb_to_hex, rgb_to_hsl

logger = logging.getLogger(__name__)


class FigmaExporter:
    """Servizio per esportare palette in formato Figma Design Tokens"""
    
    def export_to_figma_tokens(
        self, 
        colors: List[Tuple[int, int, int]],
        palette_name: str = "palette",
        naming_strategy: str = "sequential"
    ) -> Dict[str, any]:
        """
        Genera struttura JSON compatibile con Figma Design Tokens
        Formato: https://design-tokens.github.io/community-group/format/
        
        Args:
            colors: Lista di tuple RGB
            palette_name: Nome della palette (diventa gruppo in Figma)
            naming_strategy: 'sequential' (color-01) o 'hue_based' (red, blue, etc.)
        
        Returns:
            Dict rappresentante la struttura dei token
        """
        from services.css_generator import CSSGenerator
        
        # Usa CSSGenerator per generare nomi consistenti
        css_gen = CSSGenerator(palette_name=palette_name)
        
        if naming_strategy == "hue_based":
            color_names = css_gen._generate_color_names(colors, "hue_based")
        else:
            color_names = [f"color-{i+1:02d}" for i in range(len(colors))]
        
        # Costruisci struttura Design Tokens
        tokens = {
            "color": {
                palette_name: {}
            }
        }
        
        for color, name in zip(colors, color_names):
            hex_value = rgb_to_hex(color)
            hsl = rgb_to_hsl(color)
            
            tokens["color"][palette_name][name] = {
                "value": hex_value,
                "type": "color",
                "description": f"HSL: {hsl[0]:.1f}°, {hsl[1]:.1f}%, {hsl[2]:.1f}%"
            }
        
        # Aggiungi metadata
        tokens["$extensions"] = {
            "kromabot": {
                "palette_name": palette_name,
                "num_colors": len(colors),
                "generated_at": self._get_iso_timestamp()
            }
        }
        
        return tokens
    
    def save_figma_tokens(
        self, 
        tokens: Dict[str, any],
        output_path: str
    ) -> str:
        """
        Salva i token su file JSON
        
        Args:
            tokens: Struttura dei token
            output_path: Percorso del file di output
        
        Returns:
            Percorso effettivo del file salvato
        """
        # Assicurati che abbia estensione .json
        if not output_path.endswith('.json'):
            output_path += '.json'
        
        # Crea directory se non esiste
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Scrivi file con formattazione leggibile
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(tokens, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Figma tokens salvati in: {output_path}")
        return output_path
    
    def _get_iso_timestamp(self) -> str:
        """Restituisce timestamp ISO 8601"""
        from datetime import datetime
        return datetime.utcnow().isoformat() + "Z"
    
    def export_with_variants(
        self, 
        colors: List[Tuple[int, int, int]],
        palette_name: str = "palette"
    ) -> Dict[str, any]:
        """
        Versione avanzata: esporta con varianti di luminosità (50-900 scale)
        Utile per design system completi
        """
        tokens = {
            "color": {
                palette_name: {}
            }
        }
        
        for i, color in enumerate(colors):
            base_name = f"color-{i+1:02d}"
            hex_value = rgb_to_hex(color)
            hsl = rgb_to_hsl(color)
            
            # Token base
            tokens["color"][palette_name][base_name] = {
                "value": hex_value,
                "type": "color",
                "description": f"Base color {i+1}"
            }
            
            # Genera varianti di luminosità
            # Scales: 50, 100, 200, 300, 400, 500, 600, 700, 800, 900
            lightness_variants = [
                (50, min(100, hsl[2] + 40)),   # Molto chiaro
                (500, hsl[2]),                  # Base
                (900, max(0, hsl[2] - 40))     # Molto scuro
            ]
            
            for scale, lightness in lightness_variants:
                from utils.color_utils import hsl_to_rgb
                variant_rgb = hsl_to_rgb((hsl[0], hsl[1], lightness))
                variant_hex = rgb_to_hex(variant_rgb)
                
                variant_name = f"{base_name}-{scale}"
                tokens["color"][palette_name][variant_name] = {
                    "value": variant_hex,
                    "type": "color",
                    "description": f"Variant {scale} of {base_name}"
                }
        
        return tokens