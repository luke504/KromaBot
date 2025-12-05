from venv import logger
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from typing import Dict, Any

from utils import user_preferences

class CommandHandlers:
    """Gestisce i comandi del bot"""
    
    def __init__(self, config, user_preferences: user_preferences.UserPreferences):
        self.config = config
        self.default_colors = config.default_colors  # Nome più chiaro
        self.max_colors = config.max_colors
        self.min_colors = config.min_colors
        self.user_prefs = user_preferences
        self.user_settings: Dict[int, Dict[str, Any]] = {}  # Inizializza user_settings
    
    def _create_main_menu(self) -> InlineKeyboardMarkup:
        """Crea il menu principale con pulsanti inline"""
        keyboard = [
            [InlineKeyboardButton("🎨 Invia una foto", callback_data='upload_photo')],
            [InlineKeyboardButton("⚙️ Numero colori", callback_data='set_colors')],
            [InlineKeyboardButton("📖 Guida all'uso", callback_data='help')],
            [InlineKeyboardButton("ℹ️ Informazioni", callback_data='info')]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def _create_colors_menu(self) -> InlineKeyboardMarkup:
        """Crea il menu per selezione numero colori"""
        keyboard = []
        # Crea pulsanti per i numeri di colori
        for i in range(self.min_colors, self.max_colors + 1, 2):
            row = []
            if i <= self.max_colors:
                row.append(InlineKeyboardButton(f"{i} colori", callback_data=f'colors_{i}'))
            if i + 1 <= self.max_colors:
                row.append(InlineKeyboardButton(f"{i+1} colori", callback_data=f'colors_{i+1}'))
            keyboard.append(row)
        keyboard.append([InlineKeyboardButton("↩️ Torna al menu", callback_data='back_to_menu')])
        return InlineKeyboardMarkup(keyboard)
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /start"""
        if update.message is None:
            logger.warning("Update.message is None in /start")
            return
        
        user = update.message.from_user
        welcome_text = (
            "🎨 *Benvenuto nel Color Palette Bot!*\n\n"
            "Inviami una foto e io ti estrarrò una palette di colori dominanti.\n\n"  # Corretto typo
            "*Comandi disponibili:*\n"
            "/start - Messaggio di benvenuto\n"
            "/help - Guida all'uso\n"
            f"/colors <numero> - Imposta il numero di colori ({self.min_colors}-{self.max_colors})\n\n"
            "*Esempio:* `/colors 5` per 5 colori"
        )
        
        reply_markup = self._create_main_menu()
        
        if update.message:
            await update.message.reply_text(
                welcome_text, 
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        elif update.callback_query:
            await update.callback_query.message.edit_text(
                welcome_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        # Aggiunto gestione per altri tipi di update
        elif update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=welcome_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /help"""
        help_text = (
            "📖 *Come usare il bot:*\n\n"
            "1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n"
            "2. *Personalizza* - Usa `/colors <numero>` o il menu per cambiare il numero di colori\n"
            f"   (da {self.min_colors} a {self.max_colors})\n"
            "3. *Formati supportati* - JPEG, PNG, WebP\n\n"
            "Il bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi."
        )
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def set_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        if update.message is None:
            logger.warning("Update.message is None in /colors")
            
            # Prova a usare update.effective_user se disponibile
            if update.effective_user:
                user = update.effective_user
                logger.warning(f"Using effective_user: {user.id}")
                # Non possiamo rispondere senza update.message
                return
            return
        
        user = update.message.from_user
        
        if not context.args:
            # Ottieni il valore corrente dalle preferenze persistenti
            current = self.user_prefs.get_num_colors(user.id, self.default_colors)
            await update.message.reply_text(
                f"🎯 Numero attuale di colori: {current}\n"
                f"Usa: `/colors <numero>` dove <numero> è tra {self.min_colors} e {self.max_colors}",
                parse_mode='Markdown'
            )
            return
        
        try:
            num_colors = int(context.args[0])
            if self.min_colors <= num_colors <= self.max_colors:
                # Salva nelle preferenze persistenti
                self.user_prefs.set_num_colors(user.id, num_colors)
                
                # Aggiorna anche context.user_data per immediatezza
                context.user_data['num_colors'] = num_colors
                
                logger.info(f"Utente {user.id} ha impostato {num_colors} colori")
                await update.message.reply_text(
                    f"✅ Numero di colori impostato a: {num_colors}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"❌ Inserisci un numero valido tra {self.min_colors} e {self.max_colors}",
                    parse_mode='Markdown'
                )
                return None
        
        reply_markup = self._create_colors_menu()
        colors_text = (
            f"🎨 *Imposta numero di colori*\n\n"
            f"Seleziona quanti colori vuoi estrarre dalle immagini:\n"
            f"*Range:* {self.min_colors} - {self.max_colors} colori\n"
            f"*Attuale:* {current_colors} colori\n\n"  # Usa current_colors invece di default_colors
            "Puoi usare i pulsanti qui sotto o il comando `/colors <numero>`"
        )
        
        if update.message:
            await update.message.reply_text(
                colors_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        elif update.callback_query:
            await update.callback_query.message.edit_text(
                colors_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        elif update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=colors_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        
        return reply_markup
    
    def get_user_colors(self, user_id: int) -> int:
        """Restituisce il numero di colori impostato dall'utente"""
        if user_id in self.user_settings and 'num_colors' in self.user_settings[user_id]:
            return self.user_settings[user_id]['num_colors']
        return self.config.default_colors
    
    async def set_user_colors(self, user_id: int, num_colors: int) -> bool:
        """Imposta il numero di colori per un utente"""
        if self.min_colors <= num_colors <= self.max_colors:
            if user_id not in self.user_settings:
                self.user_settings[user_id] = {}
            self.user_settings[user_id]['num_colors'] = num_colors
            return True
        return False