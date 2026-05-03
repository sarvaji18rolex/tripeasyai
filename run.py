"""
WanderAI — Trip Planner
Run: python run.py
"""
from app import create_app
from config import Config

app = create_app(Config)

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════╗
║         WanderAI Trip Planner            ║
║   AI-powered · Real-time · Free APIs     ║
╚══════════════════════════════════════════╝
  → http://localhost:5000
  → Gemini AI  : set GEMINI_API_KEY in .env
  → Weather    : set OPENWEATHER_API_KEY
  → Photos     : set UNSPLASH_ACCESS_KEY
  → Places     : set OPENTRIPMAP_API_KEY
""")
    app.run(
        host="0.0.0.0",
        port=Config.PORT,
        debug=Config.DEBUG
    )
