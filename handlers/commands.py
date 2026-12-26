import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes

from utils.user_preferences import UserPreferences

logger = logging.getLogger(__name__)


class CommandHandlers:
    """Gestisce i comandi del bot"""
    
    def __init__(self, config, user_preferences: UserPreferences):
        self.config = config
        self.default_colors = config.default_colors
        self.max_colors = config.max_colors
        self.min_colors = config.min_colors
        self.user_prefs = user_preferences
    
    def _create_main_menu(self) -> InlineKeyboardMarkup:
        """Crea il menu principale con pulsanti inline"""
        keyboard = [
            [InlineKeyboardButton("🎨 Invia una foto", callback_data='upload_photo')],
            [InlineKeyboardButton("⚙️ Numero colori", callback_data='set_colors')],
            [InlineKeyboardButton("📖 Guida all'uso", callback_data='help')],
            [InlineKeyboardButton("ℹ️ Informazioni", callback_data='info')]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def _create_colors_menu(self, user_id: int = None) -> InlineKeyboardMarkup:
        """Crea il menu per selezione numero colori"""
        # Calcolo UNA SOLA VOLTA fuori dal loop
        current_num = (
            self.user_prefs.get_num_colors(user_id, self.default_colors)
            if user_id else self.default_colors
        )
        
        keyboard = []
        for i in range(self.min_colors, self.max_colors + 1, 2):
            row = []
            if i <= self.max_colors:
                emoji = "✅ " if i == current_num else ""
                row.append(InlineKeyboardButton(
                    f"{emoji}{i} colori",
                    callback_data=f'colors_{i}'
                ))
            if i + 1 <= self.max_colors:
                emoji = "✅ " if (i + 1) == current_num else ""
                row.append(InlineKeyboardButton(
                    f"{emoji}{i+1} colori",
                    callback_data=f'colors_{i+1}'
                ))
            keyboard.append(row)
        
        keyboard.append([InlineKeyboardButton(
            "↩️ Torna al menu",
            callback_data='back_to_menu'
        )])
        return InlineKeyboardMarkup(keyboard)
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /start"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /start")
            return
        
        current_colors = self.user_prefs.get_num_colors(user.id, self.default_colors)
        
        welcome_text = (
            "🎨 *Benvenuto nel Color Palette Bot!*\n\n"
            "Inviami una foto e io ti estrarrò una palette di colori dominanti.\n\n"
            "*Impostazioni attuali:*\n"
            f"• Colori estratti: {current_colors}\n\n"
            "*Comandi disponibili:*\n"
            "/start - Messaggio di benvenuto\n"
            "/help - Guida all'uso\n"
            f"/colors <numero> - Imposta il numero di colori ({self.min_colors}-{self.max_colors})\n\n"
            "*Esempio:* `/colors 5` per 5 colori"
        )
        
        reply_markup = self._create_main_menu()
        await self._send_or_edit_message(update, welcome_text, reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Gestisce il comando /help - ORA FUNZIONA ANCHE DA CALLBACK"""
        help_text = (
            "📖 *Come usare il bot:*\n\n"
            "1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n"
            "2. *Personalizza* - Usa `/colors <numero>` o il menu per cambiare il numero di colori\n"
            f"   (da {self.min_colors} a {self.max_colors})\n"
            "3. *Formati supportati* - JPEG, PNG, WebP\n\n"
            "Il bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi."
        )
        
        # FIX CRITICO: usa helper che gestisce sia message che callback_query
        await self._send_or_edit_message(update, help_text)
    
    async def set_user_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        user = self._get_user(update)
        if not user:
            logger.warning("Impossibile identificare l'utente in /colors")
            return
        
        user_id = user.id
        
        # Gestione per comando /colors con argomenti
        if update.message and context.args:
            try:
                num_colors = int(context.args[0])
                if self.min_colors <= num_colors <= self.max_colors:
                    self.user_prefs.set_num_colors(user_id, num_colors)
                    logger.info(f"Utente {user_id} ha impostato {num_colors} colori via comando")
                    
                    await update.message.reply_text(
                        f"✅ Numero di colori impostato a: {num_colors}",
                        parse_mode='Markdown'
                    )
                    return
                else:
                    await update.message.reply_text(
                        f"❌ Inserisci un numero tra {self.min_colors} e {self.max_colors}",
                        parse_mode='Markdown'
                    )
                    return
            except ValueError:
                await update.message.reply_text(
                    f"❌ Inserisci un numero valido tra {self.min_colors} e {self.max_colors}",
                    parse_mode='Markdown'
                )
                return
        
        # Gestione per menu inline o comando senza argomenti
        current_colors = self.user_prefs.get_num_colors(user_id, self.default_colors)
        
        colors_text = (
            f"🎨 *Imposta numero di colori*\n\n"
            f"Seleziona quanti colori vuoi estrarre dalle immagini:\n"
            f"*Range:* {self.min_colors} - {self.max_colors} colori\n"
            f"*Attuale:* {current_colors} colori\n\n"
            "Usa i pulsanti qui sotto per impostare. Il segno ✅ indica l'impostazione attuale."
        )
        
        reply_markup = self._create_colors_menu(user_id)
        await self._send_or_edit_message(update, colors_text, reply_markup)
    
    def get_num_colors_for_user(self, user_id: int) -> int:
        """Restituisce il numero di colori per l'utente"""
        return self.user_prefs.get_num_colors(user_id, self.default_colors)
    
    async def handle_colors_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, num_colors: int):
        """Gestisce la callback per la selezione dei colori"""
        query = update.callback_query
        user = query.from_user
        
        if self.min_colors <= num_colors <= self.max_colors:
            self.user_prefs.set_num_colors(user.id, num_colors)
            logger.info(f"Utente {user.id} ha impostato {num_colors} colori via menu")
            
            colors_text = (
                f"✅ *Numero di colori impostato a: {num_colors}*\n\n"
                f"Seleziona quanti colori vuoi estrarre dalle immagini:\n"
                f"*Range:* {self.min_colors} - {self.max_colors} colori\n"
                f"*Attuale:* {num_colors} colori\n\n"
                "Usa i pulsanti qui sotto per cambiare. Il segno ✅ indica l'impostazione attuale."
            )
            
            reply_markup = self._create_colors_menu(user.id)
            await query.message.edit_text(
                colors_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            await query.answer(
                f"❌ Numero non valido. Deve essere tra {self.min_colors} e {self.max_colors}",
                show_alert=True
            )
    
    # === HELPER METHODS (DRY - Don't Repeat Yourself) ===
    
    def _get_user(self, update: Update):
        """Estrae l'utente da update.message o update.callback_query"""
        if update.message:
            return update.message.from_user
        elif update.callback_query:
            return update.callback_query.from_user
        return None
    
    async def _send_or_edit_message(
        self,
        update: Update,
        text: str,
        reply_markup: InlineKeyboardMarkup = None
    ) -> None:
        """
        Invia un nuovo messaggio o modifica quello esistente.
        Gestisce automaticamente sia comandi che callback.
        """
        if update.message:
            await update.message.reply_text(
                text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        elif update.callback_query:
            await update.callback_query.message.edit_text(
                text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            logger.warning("Update non contiene né message né callback_query")