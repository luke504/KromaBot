<img src="logo.jpg"></img> <br>
# KromaBot 🎨

[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?logo=telegram)](https://core.telegram.org/bots)

**Language:** [🇮🇹 Italiano](README.md) | [🇬🇧 English](README.en.md) | [🇪🇸 Español](README.es.md)

KromaBot is an advanced Telegram bot designed for designers, developers and content creators. It lets you extract harmonious color palettes directly from images, analyze their color properties and generate ready-to-use CSS code.

## ✨ Main Features

*   **Intelligent Color Extraction:** K-Means clustering in the LAB color space for superior results.
*   **Accessibility Analysis (WCAG 2.1):** Automatic foreground/background contrast check for every palette combination.
*   **Harmony Detection:** Automatically identifies color schemes (complementary, triadic, analogous, etc.).
*   **Multi-Format Export:** Instant generation of CSS variables, SCSS, LESS, Tailwind configs and Figma Design Tokens.
*   **Preference Management:** User data persistence using a SQLite database.

## 🤖 Available Commands

| Command | Description |
|---|---|
| `/start` | Shows the interactive main menu and welcome message. |
| `/help` | Quick usage guide. |
| `/colors <number>` | Sets the number of colors to extract (e.g. `/colors 5`). |
| `/css [format] [flags]` | Generates and exports the palette code (see details below). |
| `/accessibility` | Analyzes WCAG contrast and suggests the best text/background pairs. |
| `/harmony` | Identifies the dominant color harmony and provides usage tips. |
| `/figma` | Exports the palette as JSON (Figma-compatible Design Tokens). |

### 📝 Focus on the `/css` command
The `/css` command is highly flexible and generates ready-to-use code in different formats:

*   **Supported formats:** `css` (default), `scss`, `less`, `tailwind`, `json`
*   **Optional flags:**
    *   `--hue`: Names colors based on their hue (e.g. `red-01`, `blue-02`).
    *   `--no-dedupe`: Keeps duplicate colors (by default they are removed for clean code).

## 🛠️ Tech Stack

*   **Language:** Python 3.10+
*   **Bot Framework:** `python-telegram-bot`
*   **Image Processing:** `Pillow` (PIL)

## 🚀 Local Installation and Run

To run KromaBot locally on your system, follow these steps:

### 1. Clone the Repository
```bash
git clone https://github.com/luke504/KromaV2Bot.git
cd KromaV2Bot
```

### 2. Set Up the Virtual Environment
```bash
python3 -m venv .
source bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root by copying the provided template and add your Telegram Bot Token:
```bash
cp .env.example .env
# Edit the .env file and set BOT_TOKEN to your bot token
```

### 5. Run the Bot
```bash
python main.py
```

## 🤝 Contributing

Contributions are highly appreciated. To propose changes or report issues:
1. Fork the project.
2. Create a feature branch (`git checkout -b feature/FeatureName`).
3. Commit your changes (`git commit -m 'feat: add new feature'`).
4. Push the branch (`git push origin feature/FeatureName`).
5. Open a Pull Request.

Please read `CONTRIBUTING.md` for full guidelines and run the test suite with `pytest` before submitting code.

## 👤 Author

Developed by **Luca Cavallaro** – Freelance Developer based in Valencia.
For collaborations or information about my services, visit my profile or contact me through the dedicated channels.

## 📄 License

This project is distributed under the MIT license. See the `LICENSE` file for further details.