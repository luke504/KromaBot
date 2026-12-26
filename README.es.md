<img src="logo.jpg"></img> <br>
# KromaBot 🎨

[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?logo=telegram)](https://core.telegram.org/bots)

**Idioma:** [🇮🇹 Italiano](README.md) | [🇬🇧 English](README.en.md) | 🇪🇸 Español (este archivo)

KromaBot es un bot avanzado para Telegram diseñado para diseñadores, desarrolladores y creadores de contenido. Permite extraer paletas de colores armoniosas directamente desde imágenes, analizar sus propiedades cromáticas y generar código CSS listo para usar.

## ✨ Funcionalidades Principales

*   **Extracción Inteligente de Colores:** Clustering K-Means en el espacio de color LAB para resultados superiores.
*   **Análisis de Accesibilidad (WCAG 2.1):** Verificación automática de contraste texto/fondo para todas las combinaciones de la paleta.
*   **Detección de Armonías:** Identifica automáticamente esquemas cromáticos (complementarios, triádicos, análogos, etc.).
*   **Exportación Multi-Formato:** Generación instantánea de variables CSS, SCSS, LESS, configuraciones Tailwind y Design Tokens para Figma.
*   **Gestión de Preferencias:** Persistencia de datos de usuario en base de datos SQLite.

## 🤖 Comandos Disponibles

| Comando | Descripción |
|---|---|
| `/start` | Muestra el menú principal interactivo y el mensaje de bienvenida. |
| `/help` | Guía rápida de uso. |
| `/colors <número>` | Establece el número de colores a extraer (ej. `/colors 5`). |
| `/css [formato] [flags]` | Genera y exporta el código de la paleta (ver detalles abajo). |
| `/accessibility` | Analiza el contraste WCAG y sugiere las mejores combinaciones texto/fondo. |
| `/harmony` | Identifica la armónia cromática dominante y ofrece consejos de uso. |
| `/figma` | Exporta la paleta en JSON (Design Tokens compatibles con Figma). |

### 📝 Enfocado en el comando `/css`
El comando `/css` es muy flexible y genera código listo para uso en distintos formatos:

*   **Formatos admitidos:** `css` (por defecto), `scss`, `less`, `tailwind`, `json`
*   **Flags opcionales:**
    *   `--hue`: Nombra los colores según su tono (ej. `red-01`, `blue-02`).
    *   `--no-dedupe`: Mantiene los colores duplicados (por defecto se eliminan para un código limpio).

## 🛠️ Stack Tecnológico

*   **Lenguaje:** Python 3.10+
*   **Framework Bot:** `python-telegram-bot`
*   **Procesamiento de Imágenes:** `Pillow` (PIL)

## 🚀 Instalación y Ejecución Local

Para ejecutar KromaBot localmente en tu sistema, sigue estos pasos:

### 1. Clonar el Repositorio
```bash
git clone https://github.com/luke504/KromaV2Bot.git
cd KromaV2Bot
```

### 2. Configurar el Entorno Virtual
```bash
python3 -m venv .
source bin/activate
```

### 3. Instalar Dependencias
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurar las Variables de Entorno
Crea un archivo `.env` en la raíz del proyecto copiando la plantilla proporcionada y añade tu Token del Bot de Telegram:
```bash
cp .env.example .env
# Edita el archivo .env y establece BOT_TOKEN con tu token
```

### 5. Ejecutar el Bot
```bash
python main.py
```

## 🤝 Contribuir

Las contribuciones son muy bienvenidas. Para proponer cambios o reportar problemas:
1. Haz un fork del proyecto.
2. Crea una rama de características (`git checkout -b feature/NombreFuncion`).
3. Haz commit de los cambios (`git commit -m 'feat: add new feature'`).
4. Empuja la rama (`git push origin feature/NombreFuncion`).
5. Abre una Pull Request.

Por favor, lee `CONTRIBUTING.md` para las guías completas y ejecuta el suite de pruebas con `pytest` antes de enviar código.

## 👤 Autor

Desarrollado por **Luca Cavallaro** – Freelance Developer en Valencia.
Para colaboraciones o información sobre mis servicios, visita mi perfil o contáctame por mis canales dedicados.

## 📄 Licencia

Este proyecto se distribuye bajo licencia MIT. Consulta el archivo `LICENSE` para más detalles.