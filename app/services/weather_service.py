"""
Weather Service - Real-time weather using OpenWeatherMap (FREE tier)
"""
import requests
from config import Config
from datetime import datetime


BASE_URL = "https://api.openweathermap.org/data/2.5"
GEO_URL = "https://api.openweathermap.org/geo/1.0"


def get_current_weather(city: str) -> dict:
    """Get current weather for a city."""
    api_key = Config.OPENWEATHER_API_KEY
    if not api_key:
        return _mock_weather(city)

    try:
        url = f"{BASE_URL}/weather"
        params = {"q": city, "appid": api_key, "units": "metric"}
        r = requests.get(url, params=params, timeout=5)
        r.raise_for_status()
        data = r.json()

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temp": round(data["main"]["temp"]),
            "feels_like": round(data["main"]["feels_like"]),
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"].title(),
            "icon": data["weather"][0]["icon"],
            "icon_url": f"https://openweathermap.org/img/wn/{data['weather'][0]['icon']}@2x.png",
            "wind_speed": data["wind"]["speed"],
            "visibility": data.get("visibility", 0) // 1000,
            "uv_index": None,
            "condition": data["weather"][0]["main"],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return _mock_weather(city)


def get_forecast(city: str, days: int = 5) -> dict:
    """Get 5-day weather forecast."""
    api_key = Config.OPENWEATHER_API_KEY
    if not api_key:
        return _mock_forecast(city, days)

    try:
        url = f"{BASE_URL}/forecast"
        params = {"q": city, "appid": api_key, "units": "metric", "cnt": days * 8}
        r = requests.get(url, params=params, timeout=5)
        r.raise_for_status()
        data = r.json()

        # Group by day
        daily = {}
        for item in data["list"]:
            date = item["dt_txt"].split(" ")[0]
            if date not in daily:
                daily[date] = {
                    "date": date,
                    "day": datetime.strptime(date, "%Y-%m-%d").strftime("%A"),
                    "temps": [],
                    "descriptions": [],
                    "icons": [],
                    "humidity": [],
                    "wind": []
                }
            daily[date]["temps"].append(item["main"]["temp"])
            daily[date]["descriptions"].append(item["weather"][0]["description"])
            daily[date]["icons"].append(item["weather"][0]["icon"])
            daily[date]["humidity"].append(item["main"]["humidity"])
            daily[date]["wind"].append(item["wind"]["speed"])

        forecast = []
        for date, d in list(daily.items())[:days]:
            forecast.append({
                "date": d["date"],
                "day": d["day"],
                "min_temp": round(min(d["temps"])),
                "max_temp": round(max(d["temps"])),
                "avg_temp": round(sum(d["temps"]) / len(d["temps"])),
                "description": d["descriptions"][0].title(),
                "icon": d["icons"][0],
                "icon_url": f"https://openweathermap.org/img/wn/{d['icons'][0]}@2x.png",
                "humidity": round(sum(d["humidity"]) / len(d["humidity"])),
                "wind_speed": round(sum(d["wind"]) / len(d["wind"]), 1)
            })

        return {"city": city, "forecast": forecast}
    except Exception as e:
        return _mock_forecast(city, days)


def _mock_weather(city: str) -> dict:
    return {
        "city": city,
        "country": "XX",
        "temp": 24,
        "feels_like": 26,
        "humidity": 65,
        "description": "Partly Cloudy",
        "icon": "02d",
        "icon_url": "https://openweathermap.org/img/wn/02d@2x.png",
        "wind_speed": 12,
        "visibility": 10,
        "condition": "Clouds",
        "timestamp": datetime.utcnow().isoformat(),
        "mock": True
    }


def _mock_forecast(city: str, days: int) -> dict:
    import random
    conditions = [("Clear", "01d", "Sunny"), ("Clouds", "03d", "Partly Cloudy"),
                  ("Rain", "10d", "Light Rain"), ("Clear", "01d", "Clear Sky")]
    forecast = []
    for i in range(days):
        cond = conditions[i % len(conditions)]
        dt = datetime.now()
        forecast.append({
            "date": f"Day {i+1}",
            "day": ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][i % 7],
            "min_temp": random.randint(18, 22),
            "max_temp": random.randint(26, 32),
            "avg_temp": random.randint(22, 28),
            "description": cond[2],
            "icon": cond[1],
            "icon_url": f"https://openweathermap.org/img/wn/{cond[1]}@2x.png",
            "humidity": random.randint(50, 80),
            "wind_speed": random.randint(5, 20)
        })
    return {"city": city, "forecast": forecast, "mock": True}
