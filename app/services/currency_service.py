"""
Currency Service - FREE exchange rates using exchangerate-api.com / frankfurter.app
"""
import requests
from datetime import datetime


FRANKFURTER_URL = "https://api.frankfurter.app"


def get_exchange_rates(base: str = "USD") -> dict:
    """Get current exchange rates (FREE - no key needed via Frankfurter)."""
    try:
        r = requests.get(f"{FRANKFURTER_URL}/latest?from={base}", timeout=8)
        r.raise_for_status()
        data = r.json()
        return {
            "base": base,
            "date": data.get("date"),
            "rates": data.get("rates", {}),
            "success": True
        }
    except Exception as e:
        return {"base": base, "rates": {}, "success": False, "error": str(e)}


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Convert currency amount."""
    try:
        url = f"{FRANKFURTER_URL}/latest"
        params = {"from": from_currency, "to": to_currency, "amount": amount}
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        data = r.json()

        converted = data["rates"].get(to_currency, 0)
        return {
            "from": from_currency,
            "to": to_currency,
            "original": amount,
            "converted": round(converted, 2),
            "rate": round(converted / amount, 4) if amount else 0,
            "date": data.get("date"),
            "success": True
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_popular_currencies() -> list:
    return [
        {"code": "USD", "name": "US Dollar", "symbol": "$"},
        {"code": "EUR", "name": "Euro", "symbol": "€"},
        {"code": "GBP", "name": "British Pound", "symbol": "£"},
        {"code": "JPY", "name": "Japanese Yen", "symbol": "¥"},
        {"code": "INR", "name": "Indian Rupee", "symbol": "₹"},
        {"code": "AUD", "name": "Australian Dollar", "symbol": "A$"},
        {"code": "CAD", "name": "Canadian Dollar", "symbol": "C$"},
        {"code": "CHF", "name": "Swiss Franc", "symbol": "CHF"},
        {"code": "CNY", "name": "Chinese Yuan", "symbol": "¥"},
        {"code": "SGD", "name": "Singapore Dollar", "symbol": "S$"},
        {"code": "AED", "name": "UAE Dirham", "symbol": "د.إ"},
        {"code": "THB", "name": "Thai Baht", "symbol": "฿"},
    ]
