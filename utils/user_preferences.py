import json
import os
import logging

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