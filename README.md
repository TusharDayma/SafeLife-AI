# SafeLife AI - Ingredient Analyzer & Fitness Companion

A Flask-based web application that uses a local Ollama LLM in an Agentic Workflow to analyze food/cosmetic ingredients and provide fitness advice.

## Features

- **Product Safety Agent**: Analyzes ingredients from URLs or uploaded images to determine safety.
- **Fitness Coach Agent**: Provides conversational lifestyle and workout advice.
- **Agentic Workflow**: Master Router Agent classifies user intent and routes to appropriate agent.

## Tech Stack

- Python, Flask
- Ollama (Local LLM)
- HTML/CSS/JS (Tailwind CSS)
- OpenCV/EasyOCR (for image processing)
- BeautifulSoup (for web scraping)

## Setup

1. Install Ollama and ensure it's running locally.
2. Install dependencies:
   ```bash
   uv sync
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open http://localhost:5000 in your browser.

## Usage

- Select "Scanner Mode" to analyze product ingredients.
- Select "Fitness Chat" for personalized fitness advice.
- Input text, paste URLs, or upload images for analysis.
