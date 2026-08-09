# 🍿 Movie Night Decider AI

The Movie Night Decider AI is a conversational agent built with Gradio and powered by OpenAI's API (via OpenRouter). It helps you pick the perfect movie based on your mood, genre preferences, or desired vibe. 

Instead of just spitting out a movie title, this agent carefully narrows down options by creating a transparent, step-by-step checklist of its thought process, filtering candidates, and even checking where the final pick is currently available to stream!

## Features
- **Conversational Interface**: Chat naturally to figure out what you want to watch.
- **Agentic Checklist**: Watch the AI think through its process step-by-step as it checks off tasks.
- **Streaming Availability**: Uses the TMDB API to tell you exactly where to stream the movie in your country.
- **Sleek UI**: Built on Gradio with an integrated dark mode.

## Project Structure
- `app.py`: The main entry point containing the Gradio web interface.
- `agent.py`: Handles the core AI logic, system prompt, and API communication.
- `state.py`: Manages the conversational state, checklist history, and completion status.
- `tools.py`: Contains the tool schemas and functions the AI uses to do its work (e.g., checking streaming platforms).
- `utils.py`: Utility functions for rich console printing.

## Setup & Installation

1. **Install Dependencies**
   Navigate to this directory and install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   The application requires API keys for OpenRouter (to access the LLM) and TMDB (to check streaming availability).
   Ensure you have a `.env` file in your working directory (or in a parent directory that `dotenv` can find) with the following keys:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   TMDB_API_KEY=your_tmdb_api_key_here
   ```

## Demo Link
https://movie-night-decider.onrender.com/
