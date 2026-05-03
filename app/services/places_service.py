"""
Places Service - Using OpenTripMap (FREE) + Nominatim OSM (FREE)
Real attractions, hotels, restaurants data
"""
import requests
from config import Config
from functools import lru_cache


NOMINATIM_URL = "https://nominatim.openstreetmap.org"
OPENTRIPMAP_URL = "https://api.opentripmap.com/0.1/en"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

HEADERS = {"User-Agent": Config.NOMINATIM_USER_AGENT}


def geocode_destination(destination: str) -> dict:
    """Convert destination name to coordinates using Nominatim (FREE)."""
    try:
        url = f"{NOMINATIM_URL}/search"
        params = {"q": destination, "format": "json", "limit": 1, "addressdetails": 1}
        r = requests.get(url, params=params, headers=HEADERS, timeout=8)
        r.raise_for_status()
        data = r.json()

        if data:
            item = data[0]
            address = item.get("address", {})
            return {
                "name": destination,
                "display_name": item.get("display_name", destination),
                "lat": float(item["lat"]),
                "lon": float(item["lon"]),
                "country": address.get("country", ""),
                "country_code": address.get("country_code", "").upper(),
                "state": address.get("state", ""),
                "city": address.get("city") or address.get("town") or address.get("village", ""),
                "place_id": item.get("place_id"),
                "osm_type": item.get("osm_type"),
                "importance": item.get("importance", 0),
                "found": True
            }
        return {"name": destination, "found": False, "lat": 0, "lon": 0}
    except Exception as e:
        return {"name": destination, "found": False, "lat": 0, "lon": 0, "error": str(e)}


def get_attractions(lat: float, lon: float, radius: int = 10000, limit: int = 20, kinds: str = "interesting_places") -> list:
    """Get attractions near coordinates using OpenTripMap (FREE)."""
    api_key = Config.OPENTRIPMAP_API_KEY

    try:
        if api_key:
            url = f"{OPENTRIPMAP_URL}/places/radius"
            params = {
                "radius": radius,
                "lon": lon,
                "lat": lat,
                "kinds": kinds,
                "limit": limit,
                "apikey": api_key,
                "format": "json",
                "rate": 2
            }
            r = requests.get(url, params=params, timeout=8)
            r.raise_for_status()
            places = r.json()

            results = []
            for p in places:
                if p.get("name"):
                    results.append({
                        "id": p.get("xid"),
                        "name": p.get("name"),
                        "lat": p["point"]["lat"],
                        "lon": p["point"]["lon"],
                        "kinds": p.get("kinds", "").split(","),
                        "rating": p.get("rate", 3),
                        "osm": p.get("osm"),
                        "wikidata": p.get("wikidata")
                    })
            return results
        else:
            return _get_attractions_overpass(lat, lon, radius, limit)

    except Exception as e:
        return _get_attractions_overpass(lat, lon, radius, limit)


def get_place_details(xid: str) -> dict:
    """Get detailed info about a place from OpenTripMap."""
    api_key = Config.OPENTRIPMAP_API_KEY
    if not api_key:
        return {}

    try:
        url = f"{OPENTRIPMAP_URL}/places/xid/{xid}"
        params = {"apikey": api_key}
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        data = r.json()

        return {
            "name": data.get("name", ""),
            "description": data.get("wikipedia_extracts", {}).get("text", ""),
            "image": data.get("preview", {}).get("source", ""),
            "url": data.get("url", ""),
            "address": data.get("address", {}),
            "opening_hours": data.get("opening_hours", ""),
            "lat": data.get("point", {}).get("lat"),
            "lon": data.get("point", {}).get("lon"),
            "kinds": data.get("kinds", "").split(","),
            "wikidata": data.get("wikidata", ""),
            "wikipedia": data.get("wikipedia", "")
        }
    except Exception:
        return {}


def _get_attractions_overpass(lat: float, lon: float, radius: int, limit: int) -> list:
    """Fallback: Get attractions using Overpass API (FREE, no key)."""
    try:
        query = f"""
[out:json][timeout:25];
(
  node["tourism"~"attraction|museum|gallery|viewpoint|theme_park|zoo|aquarium"](around:{radius},{lat},{lon});
  node["historic"~"monument|memorial|castle|ruins|archaeological_site"](around:{radius},{lat},{lon});
  node["leisure"~"park|garden|beach_resort"](around:{radius},{lat},{lon});
);
out body {limit};
"""
        r = requests.post(OVERPASS_URL, data={"data": query}, timeout=15)
        r.raise_for_status()
        data = r.json()

        results = []
        for el in data.get("elements", []):
            tags = el.get("tags", {})
            name = tags.get("name:en") or tags.get("name", "")
            if name:
                results.append({
                    "id": f"osm_{el['id']}",
                    "name": name,
                    "lat": el.get("lat", lat),
                    "lon": el.get("lon", lon),
                    "kinds": [tags.get("tourism", tags.get("historic", tags.get("leisure", "attraction")))],
                    "rating": 4.0,
                    "address": tags.get("addr:street", ""),
                    "website": tags.get("website", ""),
                    "opening_hours": tags.get("opening_hours", ""),
                    "wikidata": tags.get("wikidata", "")
                })
        return results[:limit]
    except Exception:
        return []


def search_places(query: str, lat: float = None, lon: float = None) -> list:
    """Search for specific places using Nominatim."""
    try:
        params = {
            "q": query,
            "format": "json",
            "limit": 10,
            "addressdetails": 1
        }
        if lat and lon:
            params["lat"] = lat
            params["lon"] = lon
            params["bounded"] = 0

        r = requests.get(f"{NOMINATIM_URL}/search", params=params, headers=HEADERS, timeout=8)
        r.raise_for_status()
        data = r.json()

        results = []
        for item in data:
            results.append({
                "name": item.get("display_name", "").split(",")[0],
                "full_name": item.get("display_name", ""),
                "lat": float(item["lat"]),
                "lon": float(item["lon"]),
                "type": item.get("type", "place"),
                "class": item.get("class", ""),
                "place_id": item.get("place_id"),
                "importance": item.get("importance", 0)
            })
        return results
    except Exception:
        return []


def get_nearby_hotels(lat: float, lon: float, radius: int = 5000) -> list:
    """Get nearby hotels using Overpass API (FREE)."""
    try:
        query = f"""
[out:json][timeout:20];
(
  node["tourism"="hotel"](around:{radius},{lat},{lon});
  node["tourism"="hostel"](around:{radius},{lat},{lon});
  node["tourism"="guest_house"](around:{radius},{lat},{lon});
  node["tourism"="motel"](around:{radius},{lat},{lon});
);
out body 20;
"""
        r = requests.post(OVERPASS_URL, data={"data": query}, timeout=15)
        r.raise_for_status()
        data = r.json()

        results = []
        for el in data.get("elements", []):
            tags = el.get("tags", {})
            name = tags.get("name:en") or tags.get("name", "")
            if name:
                results.append({
                    "name": name,
                    "type": tags.get("tourism", "hotel"),
                    "lat": el.get("lat"),
                    "lon": el.get("lon"),
                    "stars": tags.get("stars", ""),
                    "phone": tags.get("phone", ""),
                    "website": tags.get("website", ""),
                    "address": tags.get("addr:street", "")
                })
        return results[:20]
    except Exception:
        return []


def get_nearby_restaurants(lat: float, lon: float, radius: int = 3000) -> list:
    """Get nearby restaurants using Overpass API (FREE)."""
    try:
        query = f"""
[out:json][timeout:20];
(
  node["amenity"="restaurant"](around:{radius},{lat},{lon});
  node["amenity"="cafe"](around:{radius},{lat},{lon});
);
out body 25;
"""
        r = requests.post(OVERPASS_URL, data={"data": query}, timeout=15)
        r.raise_for_status()
        data = r.json()

        results = []
        for el in data.get("elements", []):
            tags = el.get("tags", {})
            name = tags.get("name:en") or tags.get("name", "")
            if name:
                cuisine = tags.get("cuisine", "").replace(";", ", ")
                results.append({
                    "name": name,
                    "type": tags.get("amenity", "restaurant"),
                    "cuisine": cuisine,
                    "lat": el.get("lat"),
                    "lon": el.get("lon"),
                    "phone": tags.get("phone", ""),
                    "website": tags.get("website", ""),
                    "opening_hours": tags.get("opening_hours", ""),
                    "outdoor_seating": tags.get("outdoor_seating", ""),
                    "vegetarian": tags.get("diet:vegetarian", ""),
                    "vegan": tags.get("diet:vegan", "")
                })
        return results[:25]
    except Exception:
        return []
