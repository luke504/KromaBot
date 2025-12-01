from telegram import Update
from telegram.ext import ContextTypes
from typing import Dict, Any

class CommandHandlers:
    """Gestisce i comandi del bot"""
    
    def __init__(self, config):
        self.config = config
        self.default_colors = config.default_colors
        self.max_colors = config.max_colors
        self.min_colors = config.min_colors
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /start"""
        welcome_text = (
            "🎨 *Benvenuto nel Color Palette Bot!*\n\n"
            "Inviami una foto e io ti estrarrei una palette di colori dominanti.\n\n"
            "*Comandi disponibili:*\n"
            "/start - Messaggio di benvenuto\n"
            "/help - Guida all'uso\n"
            "/colors <numero> - Imposta il numero di colori (3-10)\n\n"
            "*Esempio:* `/colors 5` per 5 colori"
        )
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /help"""
        help_text = (
            "📖 *Come usare il bot:*\n\n"
            "1. *Inviami una foto* - Estraggo automaticamente i colori dominanti\n"
            "2. *Personalizza* - Usa `/colors <numero>` per cambiare il numero di colori\n"
            f"   (da {self.min_colors} a {self.max_colors})\n"
            "3. *Formati supportati* - JPEG, PNG, WebP\n\n"
            "Il bot utilizza algoritmi di machine learning per identificare i colori più rappresentativi."
        )
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def set_colors(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Gestisce il comando /colors per impostare il numero di colori"""
        if not context.args:
            current = context.user_data.get('num_colors', self.default_colors)
            await update.message.reply_text(
                f"🎯 Numero attuale di colori: {current}\n"
                f"Usa: `/colors <numero>` dove <numero> è tra {self.min_colors} e {self.max_colors}",
                parse_mode='Markdown'
            )
            return
        
        try:
            num_colors = int(context.args[0])
            if self.min_colors <= num_colors <= self.max_colors:
                context.user_data['num_colors'] = num_colors
                await update.message.reply_text(
                    f"✅ Numero di colori impostato a: {num_colors}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"❌ Per favore inserisci un numero tra {self.min_colors} e {self.max_colors}",
                    parse_mode='Markdown'
                )
        except ValueError:
            await update.message.reply_text(
                "❌ Per favore inserisci un numero valido",
                parse_mode='Markdown'
            )