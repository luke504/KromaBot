import os
from dataclasses import dataclass
from typing import Tuple

@dataclass
class BotConfig:
    """Configurazione del bot"""
    token: str
    max_image_size: Tuple[int, int] = (1000, 1000)
    default_colors: int = 6
    max_colors: int = 10
    min_colors: int = 3
    
    @classmethod
    def from_env(cls):
        """Crea configurazione da variabili d'ambiente"""
        token = os.getenv('BOT_TOKEN')
        if not token:
            raise ValueError("BOT_TOKEN non trovato nelle variabili d'ambiente")
        return cls(token=token)