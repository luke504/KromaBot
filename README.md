<img src="logo.jpg"></img> <br>
# KromaBot 🎨

[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?logo=telegram)](https://core.telegram.org/bots)

KromaBot è un bot avanzato per Telegram progettato per designer, sviluppatori e content creator. Permette di estrarre palette di colori armoniose direttamente dalle immagini, analizzarne le proprietà cromatiche e generare codice CSS pronto all'uso.

## ✨ Funzionalità Principali

*   **Estrazione Colori da Immagine:** Analisi intelligente dei colori dominanti tramite algoritmi di clustering.
*   **Generazione Palette:** Creazione di combinazioni cromatiche bilanciate.
*   **Analisi HSL:** Conversione e analisi approfondita nello spazio colore Hue, Saturation, Lightness.
*   **Export CSS:** Generazione automatica di variabili CSS basate sulla palette estratta.
*   **Gestione Preferenze:** Salvataggio delle impostazioni personalizzate per ogni utente.

## 🛠️ Stack Tecnologico

*   **Linguaggio:** Python 3.10+
*   **Framework Bot:** `python-telegram-bot`
*   **Elaborazione Immagini:** `Pillow` (PIL)
*   **Infrastruttura:** Deploy automatizzato tramite Railway (`railway.json`, `Procfile`)

## 🚀 Installazione e Avvio Locale

Per eseguire KromaBot in locale sul Suo sistema Pop!_OS, segua questi passaggi:

### 1. Clonare il Repository
```bash
git clone https://github.com/SUO_USERNAME/KromaV2Bot.git
cd KromaV2Bot
```

### 2. Configurare l'Ambiente Virtuale
```bash
python3 -m venv .
source bin/activate
```

### 3. Installare le Dipendenze
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurare le Variabili d'Ambiente
Crei un file `.env` nella root del progetto copiando il template fornito e inserisca il Suo Token Telegram:
```bash
cp .env.example .env
# Modifichi il file .env inserendo il TELEGRAM_BOT_TOKEN
```

### 5. Avviare il Bot
```bash
python main.py
```

## ☁️ Deployment su Railway

Il progetto è pre-configurato per il deployment continuo su [Railway](https://railway.app/). 
I file `railway.json` e `Procfile` gestiscono automaticamente l'avvio del servizio. È sufficiente collegare il repository GitHub al proprio account Railway e impostare la variabile d'ambiente `TELEGRAM_BOT_TOKEN` nel pannello di controllo della piattaforma.

## 🤝 Contribuire

I contributi sono altamente apprezzati. Per proporre modifiche o segnalare anomalie:
1. Effettui il fork del progetto.
2. Crei un branch per la Sua feature (`git checkout -b feature/NomeFeature`).
3. Committi le modifiche (`git commit -m 'Aggiunta nuova feature'`).
4. Effettui il push del branch (`git push origin feature/NomeFeature`).
5. Apra una Pull Request.

La invito a leggere il file `CONTRIBUTING.md` per le linee guida complete.

## 👤 Autore

Sviluppato da **Luca Cavallaro** – Freelance Developer basato a Valencia.
Per collaborazioni o informazioni sui miei servizi, visiti il mio profilo o mi contatti tramite i canali dedicati.

## 📄 Licenza

Questo progetto è distribuito sotto licenza MIT. Consultare il file `LICENSE` per ulteriori dettagli.