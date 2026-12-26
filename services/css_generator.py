import json
import os
import re
import logging
from typing import Dict, List, Tuple, Union
from enum import Enum

import utils.color_utils as color_utils

logger = logging.getLogger(__name__)


class CSSFormat(Enum):
    """Formati CSS supportati"""
    CSS_CUSTOM_PROPERTIES = "css_custom_properties"
    SCSS_VARIABLES = "scss_variables"
    LESS_VARIABLES = "less_variables"
    SASS_VARIABLES = "sass_variables"
    TAILWIND_CONFIG = "tailwind_config"
    JSON = "json"


class CSSGenerator:
    """Generatore di variabili CSS da una palette di colori"""
    
    # Configurazione centralizzata dei formati: (prefisso, commento_inizio, commento_fine, separatore)
    _FORMAT_STYLES = {
        CSSFormat.CSS_CUSTOM_PROPERTIES: ("--", "/*", "*/", ":"),
        CSSFormat.SCSS_VARIABLES:       ("$",  "//", None, ":"),
        CSSFormat.LESS_VARIABLES:       ("@",  "//", None, ":"),
        CSSFormat.SASS_VARIABLES:       ("$",  "//", None, ":"),
    }
    
    def __init__(self, palette_name: str = "my-palette"):
        self.palette_name = self._sanitize_slug(palette_name)
        if not self.palette_name:
            self.palette_name = "palette"
            
    @staticmethod
    def _sanitize_slug(name: str) -> str:
        """Sanitizza una stringa per renderla un identificatore CSS valido"""
        # Sostituisce caratteri non alfanumerici con trattini
        slug = re.sub(r'[^a-zA-Z0-9_-]', '-', str(name).lower())
        # Rimuove trattini multipli consecutivi
        slug = re.sub(r'-+', '-', slug)
        # Rimuove trattini all'inizio e alla fine
        return slug.strip('-')

    def _validate_colors(self, colors: List[Tuple[int, ...]]) -> List[Tuple[int, int, int]]:
        """Valida e normalizza la lista di colori, gestendo RGBA e valori fuori range"""
        if not colors:
            logger.warning("Lista colori vuota fornita al generatore CSS")
            return []
            
        validated = []
        for c in colors:
            if not isinstance(c, (tuple, list)) or len(c) < 3:
                logger.warning(f"Formato colore non valido ignorato: {c}")
                continue
            
            # Gestisce RGBA prendendo solo i primi 3 canali (RGB)
            r, g, b = int(c[0]), int(c[1]), int(c[2])
            
            # Clamp tra 0 e 255 per prevenire errori di formattazione hex
            r = max(0, min(255, r))
            g = max(0, min(255, g))
            b = max(0, min(255, b))
            
            validated.append((r, g, b))
            
        return validated

    def generate_css_variables(
        self, 
        colors: List[Tuple[int, ...]], 
        format_type: CSSFormat = CSSFormat.CSS_CUSTOM_PROPERTIES,
        naming_strategy: str = "sequential",
        dedupe: bool = False
    ) -> Union[str, Dict]:
        """Genera variabili CSS dalla palette"""
        
        colors = self._validate_colors(colors)
        if not colors:
            if format_type == CSSFormat.JSON:
                return {"palette_name": self.palette_name, "colors": {}}
            return ""
            
        if dedupe:
            colors = self._deduplicate_colors(colors)

        color_names = self._generate_color_names(colors, naming_strategy)
        
        if format_type == CSSFormat.JSON:
            return self._generate_json_data(colors, color_names)
        elif format_type == CSSFormat.TAILWIND_CONFIG:
            return self._generate_tailwind_config(colors, color_names)
        elif format_type in self._FORMAT_STYLES:
            return self._generate_css_content(colors, color_names, format_type)
        else:
            raise ValueError(f"Formato CSS non supportato: {format_type}")

    def _deduplicate_colors(self, colors: List[Tuple[int, int, int]]) -> List[Tuple[int, int, int]]:
        """Rimuove colori duplicati mantenendo l'ordine di estrazione"""
        seen = set()
        unique = []
        for c in colors:
            if c not in seen:
                seen.add(c)
                unique.append(c)
        return unique

    def _generate_color_names(
        self, 
        colors: List[Tuple[int, int, int]], 
        strategy: str
    ) -> List[str]:
        """Genera nomi significativi e unici per i colori"""
        
        if strategy == "hue_based":
            names = []
            for color in colors:
                hsl = color_utils.rgb_to_hsl(color)
                hue = hsl[0]
                category = self._get_hue_category(hue)
                names.append(category)
            return self._make_unique_names(names)
        else:
            # Sequential di default (es. color-01, color-02)
            return [f"color-{i+1:02d}" for i in range(len(colors))]

    @staticmethod
    def _get_hue_category(hue: float) -> str:
        """Categorizza la tonalità in base all'hue (0-360) con soglie standardizzate"""
        if hue < 15 or hue >= 345:
            return "red"
        elif 15 <= hue < 45:
            return "orange"
        elif 45 <= hue < 75:
            return "yellow"
        elif 75 <= hue < 150:
            return "green"
        elif 150 <= hue < 195:
            return "cyan"
        elif 195 <= hue < 255:
            return "blue"
        elif 255 <= hue < 285:
            return "purple"
        else:  # 285 <= hue < 345
            return "magenta"

    def _make_unique_names(self, names: List[str]) -> List[str]:
        """Rende i nomi unici aggiungendo indici progressivi (es. red-01, red-02)"""
        from collections import Counter
        counts = Counter(names)
        seen = {}
        result = []
        
        for name in names:
            if counts[name] > 1:
                seen[name] = seen.get(name, 0) + 1
                result.append(f"{name}-{seen[name]:02d}")
            else:
                result.append(name)
                
        return result

    def _generate_css_content(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str],
        format_type: CSSFormat
    ) -> str:
        """Genera il contenuto CSS nel formato specificato usando template unificati"""
        
        prefix, comment_start, comment_end, separator = self._FORMAT_STYLES[format_type]
        lines = []
        
        # Intestazione
        if format_type == CSSFormat.CSS_CUSTOM_PROPERTIES:
            lines.append(":root {")
            lines.append(f"  {comment_start} Palette: {self.palette_name} {comment_end}")
        else:
            lines.append(f"{comment_start} Palette: {self.palette_name}")
            
        for color, name in zip(colors, color_names):
            hex_val = color_utils.rgb_to_hex(color)
            rgb_val = f"rgb({color[0]}, {color[1]}, {color[2]})"
            
            var_name = f"{prefix}{self.palette_name}-{name}"
            
            if format_type == CSSFormat.CSS_CUSTOM_PROPERTIES:
                lines.append(f"  {var_name}{separator} {hex_val}; {comment_start} {rgb_val} {comment_end}")
            else:
                lines.append(f"{var_name}{separator} {hex_val}; {comment_start} {rgb_val}")
                
        if format_type == CSSFormat.CSS_CUSTOM_PROPERTIES:
            lines.append("}")
            
        return "\n".join(lines)

    def _generate_json_data(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str]
    ) -> Dict:
        """Genera struttura dati dizionario per export JSON"""
        
        palette = {}
        for color, name in zip(colors, color_names):
            palette[name] = {
                "hex": color_utils.rgb_to_hex(color),
                "rgb": list(color),
                "hsl": [round(v, 2) for v in color_utils.rgb_to_hsl(color)]
            }
            # Aggiunge HSV solo se la funzione è disponibile in color_utils
            if hasattr(color_utils, 'rgb_to_hsv'):
                palette[name]["hsv"] = [round(v, 2) for v in color_utils.rgb_to_hsv(color)]
        
        return {
            "palette_name": self.palette_name,
            "colors": palette
        }

    def _generate_tailwind_config(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str]
    ) -> str:
        """Genera configurazione Tailwind CSS (compatibile v3)"""
        
        lines = [
            "// tailwind.config.js",
            "module.exports = {",
            "  theme: {",
            "    extend: {",
            "      colors: {",
            f"        '{self.palette_name}': {{"
        ]
        
        for color, name in zip(colors, color_names):
            hex_val = color_utils.rgb_to_hex(color)
            lines.append(f"          '{name}': '{hex_val}',")
        
        lines.extend([
            "        },",
            "      },",
            "    },",
            "  },",
            "};"
        ])
        
        return "\n".join(lines)

    def generate_css_file(
        self, 
        colors: List[Tuple[int, ...]], 
        output_path: str,
        format_type: CSSFormat = CSSFormat.CSS_CUSTOM_PROPERTIES
    ) -> str:
        """Genera e salva un file con le variabili nel formato specificato"""
        
        # Mappatura estensioni
        extensions = {
            CSSFormat.CSS_CUSTOM_PROPERTIES: ".css",
            CSSFormat.SCSS_VARIABLES: ".scss",
            CSSFormat.LESS_VARIABLES: ".less",
            CSSFormat.SASS_VARIABLES: ".sass",
            CSSFormat.TAILWIND_CONFIG: ".js",
            CSSFormat.JSON: ".json"
        }
        
        if format_type not in extensions:
            raise ValueError(f"Formato non supportato per la generazione di file: {format_type}")
            
        extension = extensions[format_type]
        
        # Normalizza percorso ed estensione
        if not output_path.endswith(extension):
            base_path = os.path.splitext(output_path)[0]
            output_path = base_path + extension
            
        # Crea directory se non esiste (previene FileNotFoundError)
        dir_name = os.path.dirname(output_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
            
        # Genera contenuto
        content = self.generate_css_variables(colors, format_type)
        
        # Serializza in stringa se è un dizionario (JSON)
        if format_type == CSSFormat.JSON:
            content = json.dumps(content, indent=2, ensure_ascii=False)
            
        # Scrivi file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        logger.debug(f"File generato con successo: {output_path}")
        return output_path

    def generate_css_text(
        self,
        colors: List[Tuple[int, ...]],
        format_type: CSSFormat = CSSFormat.CSS_CUSTOM_PROPERTIES,
        naming_strategy: str = "sequential",
        dedupe: bool = False
    ) -> str:
        """Restituisce il CSS/tokens come stringa (per invio Telegram o file)."""
        result = self.generate_css_variables(
            colors,
            format_type=format_type,
            naming_strategy=naming_strategy,
            dedupe=dedupe
        )
        if format_type == CSSFormat.JSON:
            return json.dumps(result, indent=2, ensure_ascii=False)
        return str(result)