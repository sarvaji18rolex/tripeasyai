"""
Shared utility helpers used across routes and services.
"""
import re
import math
import unicodedata
from datetime import datetime
from typing import Any, Dict, List, Optional


# ── String helpers ──────────────────────────────────────────────
def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def truncate(text: str, length: int = 200, suffix: str = "…") -> str:
    return text if len(text) <= length else text[:length].rsplit(" ", 1)[0] + suffix


def title_case(text: str) -> str:
    return re.sub(r"\b\w", lambda m: m.group().upper(), text.lower())


# ── Geo helpers ─────────────────────────────────────────────────
def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def format_coords(lat: float, lon: float) -> str:
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.4f}°{ns}, {abs(lon):.4f}°{ew}"


# ── Date / time helpers ─────────────────────────────────────────
def pretty_date(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
        return dt.strftime("%d %b %Y, %H:%M UTC")
    except Exception:
        return iso


def days_from_now(iso: str) -> int:
    try:
        dt = datetime.fromisoformat(iso).replace(tzinfo=None)
        return (dt - datetime.utcnow()).days
    except Exception:
        return 0


# ── Budget helpers ──────────────────────────────────────────────
BUDGET_LABELS: Dict[str, Dict[str, Any]] = {
    "budget":    {"label": "Budget", "emoji": "🎒", "multiplier": 1.0},
    "mid-range": {"label": "Mid-Range", "emoji": "🏨", "multiplier": 2.2},
    "luxury":    {"label": "Luxury",   "emoji": "💎", "multiplier": 5.5},
}

def budget_info(key: str) -> Dict[str, Any]:
    return BUDGET_LABELS.get(key, BUDGET_LABELS["mid-range"])


# ── Response helpers ─────────────────────────────────────────────
def success_response(data: Any, **extras) -> Dict[str, Any]:
    return {"success": True, "data": data, **extras}


def error_response(message: str, status: int = 400) -> Dict[str, Any]:
    return {"success": False, "error": message, "status": status}


# ── Sanitisation ─────────────────────────────────────────────────
def sanitize_destination(name: str) -> str:
    """Remove script-injection risk characters from destination names."""
    return re.sub(r"[<>\"'%;()&+]", "", name).strip()[:120]


# ── Category mappings for OpenTripMap kinds ──────────────────────
CATEGORY_KINDS: Dict[str, str] = {
    "attractions":  "interesting_places",
    "nature":       "natural",
    "museums":      "museums",
    "churches":     "religion",
    "architecture": "architecture",
    "food":         "foods",
    "nightlife":    "bars",
    "beaches":      "beaches",
    "parks":        "parks_and_recreation_area",
    "shopping":     "shops",
    "historic":     "historic",
    "sport":        "sport",
}

def get_kinds(category: str) -> str:
    return CATEGORY_KINDS.get(category.lower(), "interesting_places")


# ── Weather icon → emoji ──────────────────────────────────────────
WEATHER_EMOJI: Dict[str, str] = {
    "Clear": "☀️", "Clouds": "⛅", "Rain": "🌧️",
    "Drizzle": "🌦️", "Thunderstorm": "⛈️", "Snow": "❄️",
    "Mist": "🌫️", "Fog": "🌫️", "Haze": "🌫️",
    "Dust": "🌪️", "Smoke": "💨", "Tornado": "🌪️",
}

def weather_emoji(condition: str) -> str:
    return WEATHER_EMOJI.get(condition, "🌤️")
