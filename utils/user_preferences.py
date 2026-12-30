import json
import logging
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)


class UserPreferences:
    """Gestisce le preferenze utente su SQLite (con fallback al file JSON esistente).

    Mantiene l'interfaccia usata dai handlers (get_num_colors/set_num_colors/
    get_last_colors/set_last_colors/get_all_preferences) ma persistenza su SQLite
    tramite utils.database.Database.
    """

    def __init__(self, database=None, filename: str = 'user_preferences.json'):
        # `database` è un Database (utils.database). Se non fornito, si tenta
        # di crearlo con il default. Il file JSON viene usato solo per migrare
        # i dati esistenti alla prima apertura.
        if database is None:
            try:
                from utils.database import Database
                database = Database()
            except Exception as e:
                logger.error(f"Impossibile inizializzare SQLite, uso JSON: {e}")
                database = None
        self.database = database
        self.filename = filename
        self.preferences = self._load_preferences()
        # Migrazione one-shot dal JSON esistente (se presente)
        self._migrate_if_needed()

    def _load_preferences(self) -> dict:
        """Carica il JSON esistente solo se serve per migrazione iniziale."""
        try:
            import os
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Errore caricamento preferenze JSON: {e}")
        return {}

    def _migrate_if_needed(self):
        """Sposta i dati leggibili dal JSON in SQLite, poi elimina il file."""
        if self.database is None or not self.preferences:
            return
        try:
            for user_key, data in self.preferences.items():
                try:
                    user_id = int(user_key)
                except (TypeError, ValueError):
                    continue
                if 'num_colors' in data:
                    self.database.set_num_colors(user_id, int(data['num_colors']))
                if data.get('last_colors'):
                    colors = [
                        tuple(int(c) for c in color)
                        for color in data['last_colors']
                        if isinstance(color, (list, tuple)) and len(color) == 3
                    ]
                    if colors:
                        self.database.set_last_colors(user_id, colors)
                if 'lang' in data and data['lang']:
                    self.database.set_lang(user_id, str(data['lang']))
            import os
            os.remove(self.filename)
            logger.info(f"Migrazione JSON -> SQLite completata ({len(self.preferences)} utenti)")
        except Exception as e:
            logger.error(f"Errore migrazione JSON->SQLite: {e}")

    def get_num_colors(self, user_id, default):
        """Ottiene il numero di colori per un utente"""
        if self.database is not None:
            return self.database.get_num_colors(int(user_id), default)
        user_id_str = str(user_id)
        data = self.preferences.get(user_id_str) or self.preferences.get(int(user_id)) or {}
        return data.get('num_colors', default)

    def set_num_colors(self, user_id, num_colors):
        """Imposta il numero di colori per un utente"""
        if self.database is not None:
            self.database.set_num_colors(int(user_id), int(num_colors))
        else:
            user_id_str = str(user_id)
            self.preferences.setdefault(user_id_str, {})['num_colors'] = int(num_colors)
            self.save_preferences()
        logger.info(f"Preferenze aggiornate per utente {user_id}: {num_colors} colori")

    def get_all_preferences(self):
        """Ottiene tutte le preferenze (per debug)"""
        if self.database is not None:
            try:
                rows = self.database.get_all_preferences()
                return {str(uid): {"num_colors": n, "last_colors": c} for uid, n, c in rows}
            except Exception:
                pass
        return self.preferences

    def set_last_colors(self, user_id: int, colors: List[Tuple[int, int, int]]):
        """Salva gli ultimi colori estratti per l'utente"""
        if self.database is not None:
            self.database.set_last_colors(int(user_id), [tuple(int(c) for c in color) for color in colors])
        else:
            user_key = str(user_id)
            self.preferences.setdefault(user_key, {})['last_colors'] = [
                list(color) for color in colors
            ]
            self.save_preferences()

    def get_last_colors(self, user_id: int) -> List[Tuple[int, int, int]]:
        """Recupera gli ultimi colori estratti per l'utente"""
        if self.database is not None:
            return self.database.get_last_colors(int(user_id))

        user_key = str(user_id)
        prefs = self.preferences.get(user_key) or self.preferences.get(int(user_id)) or {}
        colors = prefs.get('last_colors', [])

        result = []
        for color in colors:
            if isinstance(color, (list, tuple)) and len(color) == 3:
                result.append(tuple(int(c) for c in color))
        return result

    def save_preferences(self):
        """Compatibilità: se si usa SQLite non c'è nulla da salvare; altrimenti scrive JSON."""
        if self.database is None:
            try:
                import os
                with open(self.filename, 'w') as f:
                    json.dump(self.preferences, f, indent=2)
            except Exception as e:
                logger.error(f"Errore salvataggio preferenze: {e}")

    def get_lang(self, user_id, default: str = 'it') -> str:
        """Ottiene la lingua preferita dall'utente"""
        if self.database is not None:
            return self.database.get_lang(int(user_id), default)

        user_id_str = str(user_id)
        data = self.preferences.get(user_id_str) or self.preferences.get(int(user_id)) or {}
        return data.get('lang', default)


    def set_lang(self, user_id, lang: str):
        """Imposta la lingua preferita dall'utente"""
        if self.database is not None:
            self.database.set_lang(int(user_id), lang)
        else:
            user_id_str = str(user_id)
            self.preferences.setdefault(user_id_str, {})['lang'] = lang
            self.save_preferences()
        logger.info(f"Lingua aggiornata per utente {user_id}: {lang}")