# ✈️ WanderAI — AI-Powered Trip Planner

A full-featured, production-grade trip planner built with **Python Flask** and **100% free APIs**.
Powered by **Google Gemini AI** for smart itinerary generation, natural language trip parsing, and a live chat assistant.

---

## 🚀 Quick Start

```bash
# 1. Clone / download the project
cd tripplanner

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# → Open .env and add your API keys (see below)

# 5. Run the app
python run.py
# → Open http://localhost:5000
```

---

## 🔑 Free API Keys Required

| Service | Key Variable | Free Tier | Get Key |
|---|---|---|---|
| **Google Gemini AI** ⭐ | `GEMINI_API_KEY` | 15 req/min, 1M tokens/day | [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| **OpenWeatherMap** | `OPENWEATHER_API_KEY` | 1,000 calls/day | [openweathermap.org](https://home.openweathermap.org/api_keys) |
| **Unsplash** | `UNSPLASH_ACCESS_KEY` | 50 req/hr | [unsplash.com/developers](https://unsplash.com/developers) |
| **OpenTripMap** | `OPENTRIPMAP_API_KEY` | 5,000 req/day | [opentripmap.io](https://opentripmap.io/product) |
| **Pixabay** | `PIXABAY_API_KEY` | 100 req/min | [pixabay.com/api/docs](https://pixabay.com/api/docs/) |

> **Minimum to run:** Only `GEMINI_API_KEY` is strictly required.
> All map/geo features use OpenStreetMap (no key needed).
> Photos fall back to Unsplash Source (no key needed).
> Currency uses Frankfurter.app (no key needed).

---

## 📁 File Structure

```
tripplanner/
│
├── run.py                        # ← Start here: python run.py
├── wsgi.py                       # Production WSGI entry (Gunicorn)
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── README.md
│
├── config/
│   ├── __init__.py
│   └── settings.py               # All config, reads from .env
│
└── app/
    ├── __init__.py               # Flask app factory (create_app)
    │
    ├── models/
    │   ├── __init__.py
    │   └── trip.py               # TripRequest, Itinerary, Destination dataclasses
    │
    ├── routes/
    │   ├── __init__.py
    │   ├── main.py               # Page routes: /, /plan, /destination, /explore
    │   └── api.py                # JSON API: /api/ai/*, /api/weather/*, /api/places/*
    │
    ├── services/
    │   ├── __init__.py
    │   ├── gemini_service.py     # Gemini AI: itinerary, insights, chat, NLP
    │   ├── weather_service.py    # OpenWeatherMap: current + forecast
    │   ├── places_service.py     # OpenTripMap + Nominatim + Overpass
    │   ├── image_service.py      # Unsplash + Pixabay + fallback
    │   └── currency_service.py  # Frankfurter.app exchange rates
    │
    ├── utils/
    │   ├── __init__.py
    │   └── helpers.py            # Slugify, haversine, budget info, weather emoji
    │
    ├── static/
    │   ├── css/
    │   │   ├── main.css          # Global styles, nav, hero, cards, layout
    │   │   └── planner.css       # Planner, itinerary, destination, explore styles
    │   └── js/
    │       ├── main.js           # Global: nav scroll, toast, API helpers, chat, currency
    │       ├── home.js           # Homepage: hero BG, search autocomplete, NLP, filters
    │       ├── planner.js        # Trip planner: form, AI generation, render, map, tabs
    │       ├── destination.js    # Destination page: gallery, weather, tabs, map, tips
    │       └── explore.js        # Explore page: search, filter, quick-view modal
    │
    └── templates/
        ├── base.html             # Master layout: nav, footer, chat widget, currency modal
        └── pages/
            ├── index.html        # Homepage with hero search
            ├── plan.html         # Trip planner form + live preview
            ├── itinerary.html    # Standalone saved itinerary view
            ├── destination.html  # Destination detail: gallery, tabs, map
            ├── explore.html      # Browse all destinations with quick-view
            ├── about.html        # Tech stack, setup guide, API info
            └── 404.html          # Error page
```

---

## 🌐 API Endpoints

### Pages
| Route | Description |
|---|---|
| `GET /` | Homepage with search |
| `GET /plan?destination=X&days=5` | Trip planner |
| `GET /destination/<name>` | Destination detail page |
| `GET /explore` | Browse all destinations |
| `GET /itinerary` | Saved itinerary viewer |

### JSON API
| Endpoint | Description |
|---|---|
| `POST /api/ai/itinerary` | Generate full itinerary (Gemini) |
| `POST /api/ai/chat` | AI travel chat assistant |
| `POST /api/ai/parse-preferences` | NLP: parse natural language trip description |
| `GET /api/ai/recommendations?destination=X&category=Y` | AI place recommendations |
| `GET /api/ai/tips?destination=X&type=safety` | AI travel tips |
| `GET /api/destination/insights?destination=X` | Full destination insights |
| `GET /api/destination/info?destination=X` | Geo + images |
| `GET /api/destination/search?q=X` | Autocomplete search |
| `GET /api/weather/current?city=X` | Live weather |
| `GET /api/weather/forecast?city=X&days=5` | 5-day forecast |
| `GET /api/places/attractions?lat=X&lon=Y` | Nearby attractions |
| `GET /api/places/hotels?lat=X&lon=Y` | Nearby hotels |
| `GET /api/places/restaurants?lat=X&lon=Y` | Nearby restaurants |
| `GET /api/currency/convert?amount=X&from=USD&to=EUR` | Currency conversion |
| `GET /api/currency/rates?base=USD` | Exchange rates |

---

## 🏗️ Features

- 🤖 **Gemini AI Itinerary** — Day-by-day plans with morning/afternoon/evening slots, meals, transport, budget
- 🧠 **Natural Language Input** — "7 days in Japan on a budget, love food and temples"
- 💬 **AI Chat Assistant** — Ask any travel question, context-aware per destination
- 🌤️ **Live Weather** — Current conditions + 5-day forecast (OpenWeatherMap)
- 🗺️ **Interactive Maps** — Leaflet + OpenStreetMap, pins for attractions/hotels/restaurants
- 📍 **Real Places Data** — OpenTripMap + Overpass API (no key needed for OSM)
- 📸 **Travel Photos** — Unsplash, Pixabay, with free fallback (no key needed)
- 💱 **Currency Converter** — 30+ currencies, Frankfurter.app (no key needed)
- 🎒 **Packing Checklist** — Interactive, auto-categorised by AI
- 🛡️ **Travel Tips** — Safety, cultural, money, transport tips per destination

---

## 🚀 Production Deployment

```bash
# Install gunicorn
pip install gunicorn

# Run with Gunicorn (4 workers)
gunicorn -w 4 -b 0.0.0.0:5000 wsgi:application
```

---

## 📄 License

MIT — free to use, modify, and deploy.
