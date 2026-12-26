import json
import os
import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)

class UserPreferences:
    """Gestisce le preferenze utente in modo persistente"""
    
    def __init__(self, filename='user_preferences.json'):
        self.filename = filename
        self.preferences = self._load_preferences()
    
    def _load_preferences(self):
        """Carica le preferenze dal file JSON"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Errore caricamento preferenze: {e}")
        return {}
    
    def save_preferences(self):
        """Salva le preferenze su file JSON"""
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.preferences, f, indent=2)
        except Exception as e:
            logger.error(f"Errore salvataggio preferenze: {e}")
    
    def get_num_colors(self, user_id, default):
        """Ottiene il numero di colori per un utente"""
        user_id_str = str(user_id)
        return self.preferences.get(user_id_str, {}).get('num_colors', default)
    
    def set_num_colors(self, user_id, num_colors):
        """Imposta il numero di colori per un utente"""
        user_id_str = str(user_id)
        
        if user_id_str not in self.preferences:
            self.preferences[user_id_str] = {}
        
        self.preferences[user_id_str]['num_colors'] = num_colors
        self.save_preferences()
        logger.info(f"Preferenze aggiornate per utente {user_id}: {num_colors} colori")
    
    def get_all_preferences(self):
        """Ottiene tutte le preferenze (per debug)"""
        return self.preferences

    def set_last_colors(self, user_id: int, colors: List[Tuple[int, int, int]]):
        """Salva gli ultimi colori estratti per l'utente"""
        user_key = str(user_id)
        
        # Crea il dizionario delle preferenze se non esiste
        if user_key not in self.preferences:
            self.preferences[user_key] = {}
        
        # Salva i colori
        self.preferences[user_key]['last_colors'] = colors
        self.save_preferences()

    def get_last_colors(self, user_id: int) -> List[Tuple[int, int, int]]:
        """Recupera gli ultimi colori estratti per l'utente"""
        user_key = str(user_id)
        prefs = self.preferences.get(user_key, {})
        colors = prefs.get('last_colors', [])
        
        # Converte le liste in tuple e assicura che i valori siano interi
        # Questo è necessario perché JSON serializza le tuple come liste
        # e potrebbe convertire i numeri in stringhe
        result = []
        for color in colors:
            if isinstance(color, (list, tuple)) and len(color) == 3:
                # Converte ogni componente in intero
                rgb_tuple = tuple(int(c) for c in color)
                result.append(rgb_tuple)
        
        return result