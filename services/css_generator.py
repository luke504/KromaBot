import json
from typing import Dict, List, Tuple, Union
from dataclasses import dataclass
from enum import Enum
import utils.color_utils as color_utils

class CSSFormat(Enum):
    """Formati CSS supportati"""
    CSS_CUSTOM_PROPERTIES = "css_custom_properties"
    SCSS_VARIABLES = "scss_variables"
    LESS_VARIABLES = "less_variables"
    SASS_VARIABLES = "sass_variables"
    TAILWIND_CONFIG = "tailwind_config"
    JSON = "json"

@dataclass
class CSSVariable:
    """Rappresenta una variabile CSS"""
    name: str
    value: str
    description: str = ""
    hex_value: str = ""
    rgb_value: str = ""
    
class CSSGenerator:
    """Generatore di variabili CSS da una palette di colori"""
    
    def __init__(self, palette_name: str = "my-palette"):
        self.palette_name = palette_name
        self.prefix = "--"  # Prefisso per custom properties
        
    def generate_css_variables(
        self, 
        colors: List[Tuple[int, int, int]], 
        format_type: CSSFormat = CSSFormat.CSS_CUSTOM_PROPERTIES,
        naming_strategy: str = "sequential"  # "sequential", "hue_based", "lightness_based"
    ) -> Union[str, Dict]:
        """Genera variabili CSS dalla palette"""
        
        # Genera i nomi dei colori
        color_names = self._generate_color_names(colors, naming_strategy)
        
        if format_type == CSSFormat.JSON:
            return self._generate_json(colors, color_names)
        elif format_type == CSSFormat.TAILWIND_CONFIG:
            return self._generate_tailwind_config(colors, color_names)
        else:
            return self._generate_css_content(colors, color_names, format_type)
    
    def _generate_color_names(
        self, 
        colors: List[Tuple[int, int, int]], 
        strategy: str
    ) -> List[str]:
        """Genera nomi significativi per i colori"""
        
        if strategy == "sequential":
            return [f"color-{i+1:02d}" for i in range(len(colors))]
        elif strategy == "hue_based":
            names = []
            for color in colors:
                hsl = color_utils.rgb_to_hsl(color)
                hue = hsl[0]
                # Categorizza per tonalità
                if 0 <= hue < 30 or hue >= 330:
                    category = "red"
                elif 30 <= hue < 90:
                    category = "yellow"
                elif 90 <= hue < 150:
                    category = "green"
                elif 150 <= hue < 210:
                    category = "cyan"
                elif 210 <= hue < 270:
                    category = "blue"
                elif 270 <= hue < 330:
                    category = "magenta"
                names.append(category)
            return self._make_unique_names(names)
        else:
            return [f"color-{i+1}" for i in range(len(colors))]
    
    def _make_unique_names(self, names: List[str]) -> List[str]:
        """Rende i nomi unici aggiungendo numeri se necessario"""
        from collections import Counter
        counter = Counter(names)
        result = []
        seen = {}
        
        for name in names:
            if name in seen:
                seen[name] += 1
                result.append(f"{name}-{seen[name]}")
            else:
                seen[name] = 1
                if counter[name] > 1:
                    result.append(f"{name}-1")
                else:
                    result.append(name)
        return result
    
    def _generate_css_content(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str],
        format_type: CSSFormat
    ) -> str:
        """Genera il contenuto CSS nel formato specificato"""
        
        lines = []
        
        if format_type == CSSFormat.CSS_CUSTOM_PROPERTIES:
            lines.append(f":root {{")
            lines.append(f"  /* Palette: {self.palette_name} */")
            for color, name in zip(colors, color_names):
                hex_val = color_utils.rgb_to_hex(color)
                rgb_val = f"rgb({color[0]}, {color[1]}, {color[2]})"
                lines.append(f"  --{self.palette_name}-{name}: {hex_val}; /* {rgb_val} */")
            lines.append(f"}}")
            
        elif format_type == CSSFormat.SCSS_VARIABLES:
            lines.append(f"// Palette: {self.palette_name}")
            for color, name in zip(colors, color_names):
                hex_val = color_utils.rgb_to_hex(color)
                rgb_val = f"rgb({color[0]}, {color[1]}, {color[2]})"
                lines.append(f"${self.palette_name}-{name}: {hex_val}; // {rgb_val}")
                
        elif format_type == CSSFormat.LESS_VARIABLES:
            lines.append(f"// Palette: {self.palette_name}")
            for color, name in zip(colors, color_names):
                hex_val = color_utils.rgb_to_hex(color)
                rgb_val = f"rgb({color[0]}, {color[1]}, {color[2]})"
                lines.append(f"@{self.palette_name}-{name}: {hex_val}; // {rgb_val}")
                
        elif format_type == CSSFormat.SASS_VARIABLES:
            lines.append(f"// Palette: {self.palette_name}")
            for color, name in zip(colors, color_names):
                hex_val = color_utils.rgb_to_hex(color)
                rgb_val = f"rgb({color[0]}, {color[1]}, {color[2]})"
                lines.append(f"${self.palette_name}-{name}: {hex_val}  // {rgb_val}")
        
        return "\n".join(lines)
    
    def _generate_json(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str]
    ) -> Dict:
        """Genera configurazione JSON"""
        
        palette = {}
        for color, name in zip(colors, color_names):
            palette[name] = {
                "hex": color_utils.rgb_to_hex(color),
                "rgb": color,
                "hsl": color_utils.rgb_to_hsl(color),
                "hsv": color_utils.rgb_to_hsv(color)
            }
        
        return {
            "palette_name": self.palette_name,
            "colors": palette
        }
    
    def _generate_tailwind_config(
        self, 
        colors: List[Tuple[int, int, int]], 
        color_names: List[str]
    ) -> str:
        """Genera configurazione Tailwind CSS"""
        
        lines = []
        lines.append("// tailwind.config.js")
        lines.append("module.exports = {")
        lines.append("  theme: {")
        lines.append("    extend: {")
        lines.append(f"      colors: {{")
        lines.append(f"        '{self.palette_name}': {{")
        
        for color, name in zip(colors, color_names):
            hex_val = color_utils.rgb_to_hex(color)
            lines.append(f"          '{name}': '{hex_val}',")
        
        lines.append(f"        }},")
        lines.append(f"      }},")
        lines.append(f"    }},")
        lines.append(f"  }},")
        lines.append(f"}}")
        
        return "\n".join(lines)
    
    def generate_css_file(
        self, 
        colors: List[Tuple[int, int, int]], 
        output_path: str,
        format_type: CSSFormat = CSSFormat.CSS_CUSTOM_PROPERTIES
    ):
        """Genera e salva un file CSS con le variabili"""
        
        css_content = self.generate_css_variables(colors, format_type)
        
        # Determina l'estensione del file
        extensions = {
            CSSFormat.CSS_CUSTOM_PROPERTIES: ".css",
            CSSFormat.SCSS_VARIABLES: ".scss",
            CSSFormat.LESS_VARIABLES: ".less",
            CSSFormat.SASS_VARIABLES: ".sass",
            CSSFormat.TAILWIND_CONFIG: ".js",
            CSSFormat.JSON: ".json"
        }
        
        extension = extensions.get(format_type, ".css")
        
        # Assicurati che il percorso abbia la giusta estensione
        if not output_path.endswith(extension):
            output_path += extension
        
        # Scrivi il file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(css_content)
        
        return output_path