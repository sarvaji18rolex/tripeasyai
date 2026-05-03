"""
Place Details Service - Enhanced information about attractions
Uses free sources: Wikipedia, OpenStreetMap, OpenTripMap
Fetches descriptions, images, ratings, opening hours
"""
import requests
from config import Config
import json


WIKIPEDIA_URL = "https://en.wikipedia.org/w/api.php"
OPENTRIPMAP_URL = "https://api.opentripmap.com/0.1/en"


def get_place_description_from_wikipedia(place_name: str) -> dict:
    """Get description of a place from Wikipedia"""
    try:
        headers = {
            "User-Agent": "TripPlannerApp/1.0 (https://github.com/tripplanner; contact@example.com)"
        }
        params = {
            "action": "query",
            "format": "json",
            "titles": place_name,
            "prop": "extracts|pageimages",
            "exintro": True,
            "explaintext": True,
            "piprop": "thumbnail",
            "pithumbsize": 500,
            "redirects": 1
        }
        response = requests.get(WIKIPEDIA_URL, params=params, headers=headers, timeout=8)
        response.raise_for_status()
        data = response.json()
        
        pages = data.get("query", {}).get("pages", {})
        for page_id, page in pages.items():
            if page_id != "-1":  # Not a redirect miss
                return {
                    "title": page.get("title", place_name),
                    "description": page.get("extract", ""),
                    "image": page.get("thumbnail", {}).get("source", ""),
                    "source": "wikipedia",
                    "found": True
                }
        return {"found": False, "source": "wikipedia"}
    except Exception as e:
        return {"found": False, "source": "wikipedia", "error": str(e)}


def get_place_details_opentripmap(xid: str) -> dict:
    """Get detailed place info from OpenTripMap"""
    api_key = Config.OPENTRIPMAP_API_KEY
    if not api_key:
        return {}
    
    try:
        url = f"{OPENTRIPMAP_URL}/places/xid/{xid}"
        params = {"apikey": api_key}
        response = requests.get(url, params=params, timeout=8)
        response.raise_for_status()
        data = response.json()
        
        return {
            "name": data.get("name", ""),
            "description": data.get("wikipedia_extracts", {}).get("text", ""),
            "address": data.get("address", {}).get("address", ""),
            "phone": data.get("info", {}).get("phone", ""),
            "website": data.get("info", {}).get("website", ""),
            "opening_hours": data.get("info", {}).get("opening_hours", ""),
            "rate": data.get("rate", ""),
            "url": data.get("url", ""),
            "preview": data.get("preview", {}),
            "image": data.get("image", ""),
            "source": "opentripmap"
        }
    except Exception as e:
        return {"error": str(e), "source": "opentripmap"}


def get_enhanced_place_info(place_name: str, lat: float = None, lon: float = None, xid: str = None) -> dict:
    """Get enhanced information about a place combining multiple sources"""
    result = {
        "name": place_name,
        "description": "",
        "image": "",
        "website": "",
        "opening_hours": "",
        "phone": "",
        "rating": 0,
        "sources": []
    }
    
    # First try OpenTripMap if we have xid
    if xid:
        otm_data = get_place_details_opentripmap(xid)
        if otm_data.get("description"):
            result["description"] = otm_data.get("description", "")
            result["sources"].append("opentripmap")
        if otm_data.get("image"):
            result["image"] = otm_data.get("image", "")
        if otm_data.get("website"):
            result["website"] = otm_data.get("website", "")
        if otm_data.get("opening_hours"):
            result["opening_hours"] = otm_data.get("opening_hours", "")
        if otm_data.get("phone"):
            result["phone"] = otm_data.get("phone", "")
        result["rating"] = otm_data.get("rate", 0)
    
    # Then try Wikipedia for better description if needed
    wiki_data = get_place_description_from_wikipedia(place_name)
    if wiki_data.get("found"):
        if not result["description"]:
            result["description"] = wiki_data.get("description", "")[:500]  # Limit to 500 chars
        if not result["image"] and wiki_data.get("image"):
            result["image"] = wiki_data.get("image", "")
        result["sources"].append("wikipedia")
    
    # If no image from any source, use our image service as fallback
    if not result["image"]:
        from .image_service import get_place_image
        try:
            fallback_image = get_place_image(place_name, "")
            if fallback_image:
                result["image"] = fallback_image
                result["sources"].append("unsplash")
        except Exception:
            pass
    
    return result


def get_category_specific_places(category: str, lat: float, lon: float, radius: int = 5000, limit: int = 10) -> list:
    """Get specific category of places (restaurants, hotels, museums, etc.)"""
    api_key = Config.OPENTRIPMAP_API_KEY
    if not api_key:
        return []
    
    # Map categories to OpenTripMap kinds
    category_map = {
        "restaurants": "restaurants,cafes",
        "hotels": "hotels,motels,guest_houses",
        "museums": "museums,galleries,exhibition_halls",
        "parks": "parks,scenic_viewpoints",
        "temples": "temples,churches,mosques,shrines",
        "shopping": "shops,markets",
        "nightlife": "bars,pubs,clubs",
        "beaches": "beaches,swimming_pools",
        "transport": "airports,bus_stations,train_stations",
    }
    
    kinds = category_map.get(category, "interesting_places")
    
    try:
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
        response = requests.get(url, params=params, timeout=8)
        response.raise_for_status()
        places = response.json()
        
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
                    "category": category
                })
        return results
    except Exception as e:
        return []


def get_restaurant_suggestions(destination: str, cuisine: str = None) -> list:
    """Get restaurant suggestions for a destination"""
    suggestions = []
    
    # Use popular restaurant categories
    cuisines = [cuisine] if cuisine else ["italian", "asian", "seafood", "vegetarian", "local"]
    
    for c in cuisines[:3]:  # Limit to 3 cuisines
        suggestion = {
            "cuisine": c.title(),
            "emoji": get_cuisine_emoji(c),
            "booking_links": {
                "google_maps": f"https://www.google.com/maps/search/{c}+restaurants+in+{destination}/",
                "tripadvisor": f"https://www.tripadvisor.com/Search?q={c}+restaurants+in+{destination}",
                "yelp": f"https://www.yelp.com/search?find_desc={c}+Restaurants&find_loc={destination}",
                "zomato": f"https://www.zomato.com/search?q={c}+restaurants+in+{destination}"
            }
        }
        suggestions.append(suggestion)
    
    return suggestions


def get_cuisine_emoji(cuisine: str) -> str:
    """Get emoji for cuisine type"""
    emojis = {
        "italian": "🍝",
        "asian": "🥢",
        "seafood": "🦞",
        "vegetarian": "🥗",
        "local": "🍲",
        "mexican": "🌮",
        "indian": "🍛",
        "japanese": "🍣",
        "thai": "🍜",
        "french": "🥖",
        "bbq": "🍖",
        "burger": "🍔",
        "pizza": "🍕",
        "dessert": "🍰"
    }
    return emojis.get(cuisine.lower(), "🍽️")


def get_place_nearby_info(lat: float, lon: float, place_name: str = "") -> dict:
    """Get comprehensive info about places nearby"""
    result = {
        "place_name": place_name,
        "coordinates": {"lat": lat, "lon": lon},
        "categories": {}
    }
    
    categories = ["restaurants", "hotels", "museums", "parks", "shopping", "nightlife", "transport"]
    
    for category in categories:
        result["categories"][category] = get_category_specific_places(category, lat, lon, radius=3000, limit=5)
    
    return result


def get_travel_tips_for_place(destination: str) -> dict:
    """Get travel tips and information for a destination"""
    wiki_data = get_place_description_from_wikipedia(destination)
    
    tips = {
        "destination": destination,
        "description": wiki_data.get("description", "")[:300] if wiki_data.get("found") else "",
        "tips": {
            "best_time_to_visit": get_best_time_to_visit(destination),
            "local_customs": get_local_customs(destination),
            "must_try_foods": get_must_try_foods(destination),
            "transportation": get_transportation_tips(destination),
            "safety_tips": get_safety_tips(destination),
            "currency_info": get_currency_info(destination),
            "language_tips": get_language_tips(destination)
        }
    }
    
    return tips


def get_best_time_to_visit(destination: str) -> str:
    """Get best time to visit based on destination"""
    best_times = {
        "paris": "April-May, September-October (spring & fall)",
        "tokyo": "March-April, October-November (cherry blossoms & autumn colors)",
        "bali": "April-October (dry season)",
        "new york": "September-November, March-May",
        "bangkok": "November-February (cool & dry)",
        "london": "May-September (warmest months)",
        "barcelona": "May, September-October",
        "dubai": "November-March",
        "singapore": "February-April",
        "amsterdam": "April-May, September-October"
    }
    return best_times.get(destination.lower(), "Check local climate patterns")


def get_local_customs(destination: str) -> list:
    """Get local customs for a destination"""
    customs = {
        "japan": ["Remove shoes indoors", "Bow when greeting", "Don't tip", "Respect personal space"],
        "thailand": ["Respect the monarchy", "Use 'Wai' greeting", "Don't point at people", "Remove shoes at temples"],
        "india": ["Respect religious customs", "Use right hand for eating", "Remove shoes when entering homes"],
        "italy": ["Greet with two cheeks kiss", "Dress modestly in churches", "Don't rush meals"],
        "france": ["Learn basic French phrases", "Don't rush in restaurants", "Dress elegantly"],
        "middle_east": ["Dress modestly", "Respect prayer times", "Use right hand for eating"]
    }
    return customs.get(destination.lower(), ["Be respectful of local culture and traditions"])


def get_must_try_foods(destination: str) -> list:
    """Get must-try foods for a destination"""
    foods = {
        "tokyo": ["Sushi", "Ramen", "Tempura", "Okonomiyaki", "Takoyaki"],
        "bangkok": ["Pad Thai", "Tom Yum", "Green Curry", "Mango Sticky Rice"],
        "paris": ["Croissants", "Crêpes", "Escargot", "Coq au Vin", "Macarons"],
        "rome": ["Carbonara", "Cacio e Pepe", "Carciofi alla Romana", "Gelato"],
        "mexico city": ["Tacos al Pastor", "Mole", "Tamales", "Elote", "Churros"],
        "dubai": ["Shawarma", "Hummus", "Mezze", "Biryani"],
        "new york": ["Bagels", "Pizza", "Hot Dogs", "Cheesecake"],
        "barcelona": ["Paella", "Escalivada", "Bombas", "Crema Catalana"]
    }
    return foods.get(destination.lower(), ["Try local specialties and street food"])


def get_transportation_tips(destination: str) -> str:
    """Get transportation tips for a destination"""
    tips = {
        "tokyo": "Use Suica card for public transport. Metro is efficient and clean.",
        "bangkok": "BTS Skytrain & MRT are best. Tuk-tuks are fun but negotiate prices.",
        "paris": "Get a Paris Visite pass for unlimited metro, bus, and RER.",
        "rome": "Get a Roma Pass. Metro, bus, and tram are affordable.",
        "london": "Use Oyster card for TfL transport. Tubes run frequently.",
        "singapore": "MRT is excellent and affordable. Taxis use meters.",
        "new york": "MetroCard for subway. Taxis are expensive. Walk when possible.",
        "dubai": "Metro is modern & clean. Taxis are metered."
    }
    return tips.get(destination.lower(), "Check local public transport options and get transit passes")


def get_safety_tips(destination: str) -> list:
    """Get safety tips for a destination"""
    tips = {
        "general": [
            "Keep valuables in hotel safe",
            "Be aware of pickpockets in crowded areas",
            "Keep copies of important documents",
            "Register with your embassy",
            "Keep emergency numbers handy"
        ],
        "high_risk": ["Avoid political demonstrations", "Don't display expensive items"],
        "normal": ["Standard travel precautions", "Be aware of surroundings"]
    }
    return tips.get(destination.lower(), tips["general"])


def get_currency_info(destination: str) -> dict:
    """Get currency information for a destination"""
    currencies = {
        "japan": {"code": "JPY", "symbol": "¥", "name": "Japanese Yen"},
        "thailand": {"code": "THB", "symbol": "฿", "name": "Thai Baht"},
        "france": {"code": "EUR", "symbol": "€", "name": "Euro"},
        "italy": {"code": "EUR", "symbol": "€", "name": "Euro"},
        "uk": {"code": "GBP", "symbol": "£", "name": "British Pound"},
        "usa": {"code": "USD", "symbol": "$", "name": "US Dollar"},
        "india": {"code": "IND", "symbol": "₹", "name": "Indian Rupee"},
        "mexico": {"code": "MXN", "symbol": "$", "name": "Mexican Peso"},
        "dubai": {"code": "AED", "symbol": "د.إ", "name": "UAE Dirham"},
        "singapore": {"code": "SGD", "symbol": "$", "name": "Singapore Dollar"}
    }
    return currencies.get(destination.lower(), {"code": "USD", "symbol": "$", "name": "Currency"})


def get_language_tips(destination: str) -> dict:
    """Get language tips for a destination"""
    tips = {
        "japan": {"language": "Japanese", "phrases": ["Ohayou gozaimasu (Good morning)", "Arigatou (Thank you)", "Sumimasen (Excuse me)"]},
        "thailand": {"language": "Thai", "phrases": ["Sawasdee krap (Hello)", "Kop khun (Thank you)", "Mai pet (Not spicy)"]},
        "france": {"language": "French", "phrases": ["Bonjour (Hello)", "Merci (Thank you)", "Au revoir (Goodbye)"]},
        "italy": {"language": "Italian", "phrases": ["Ciao (Hello/Goodbye)", "Grazie (Thank you)", "Scusa (Excuse me)"]},
        "spain": {"language": "Spanish", "phrases": ["Hola (Hello)", "Gracias (Thank you)", "Perdón (Excuse me)"]},
        "germany": {"language": "German", "phrases": ["Guten Tag (Hello)", "Danke (Thank you)", "Entschuldigung (Excuse me)"]},
    }
    return tips.get(destination.lower(), {"language": "English", "phrases": ["Common phrases available in English"]})
