"""
Image Service - FREE images from Unsplash + Pixabay
"""
import requests
from config import Config
import hashlib


UNSPLASH_URL = "https://api.unsplash.com"
PIXABAY_URL = "https://pixabay.com/api/"


def get_destination_images(destination: str, count: int = 6) -> list:
    """Get beautiful destination images from Unsplash or Pixabay."""
    images = _get_unsplash_images(destination, count)
    if not images:
        images = _get_pixabay_images(destination, count)
    if not images:
        images = _get_fallback_images(destination, count)
    return images


def _get_unsplash_images(query: str, count: int) -> list:
    api_key = Config.UNSPLASH_ACCESS_KEY
    if not api_key:
        return []

    try:
        url = f"{UNSPLASH_URL}/search/photos"
        params = {
            "query": f"{query} travel tourism",
            "per_page": count,
            "orientation": "landscape",
            "content_filter": "high"
        }
        headers = {"Authorization": f"Client-ID {api_key}"}
        r = requests.get(url, params=params, headers=headers, timeout=8)
        r.raise_for_status()
        data = r.json()

        images = []
        for photo in data.get("results", []):
            images.append({
                "url": photo["urls"]["regular"],
                "thumb": photo["urls"]["small"],
                "full": photo["urls"]["full"],
                "alt": photo.get("alt_description", query),
                "photographer": photo["user"]["name"],
                "photographer_url": photo["user"]["links"]["html"],
                "source": "unsplash",
                "color": photo.get("color", "#333"),
                "width": photo["width"],
                "height": photo["height"]
            })
        return images
    except Exception:
        return []


def _get_pixabay_images(query: str, count: int) -> list:
    api_key = Config.PIXABAY_API_KEY
    if not api_key:
        return []

    try:
        params = {
            "key": api_key,
            "q": f"{query} travel",
            "image_type": "photo",
            "orientation": "horizontal",
            "category": "travel",
            "per_page": count,
            "safesearch": "true"
        }
        r = requests.get(PIXABAY_URL, params=params, timeout=8)
        r.raise_for_status()
        data = r.json()

        images = []
        for hit in data.get("hits", []):
            images.append({
                "url": hit["webformatURL"],
                "thumb": hit["previewURL"],
                "full": hit["largeImageURL"],
                "alt": query,
                "photographer": hit["user"],
                "photographer_url": f"https://pixabay.com/users/{hit['user']}/",
                "source": "pixabay",
                "color": "#333",
                "width": hit["imageWidth"],
                "height": hit["imageHeight"]
            })
        return images
    except Exception:
        return []


def _get_fallback_images(destination: str, count: int) -> list:
    """Use Unsplash Source for random travel images (completely free, no key)."""
    encoded = destination.replace(" ", "+")
    base_queries = [
        f"travel,{encoded}",
        f"tourism,{encoded}",
        f"cityscape,{encoded}",
        f"architecture,{encoded}",
        f"landscape,{encoded}",
        f"culture,{encoded}"
    ]

    images = []
    for i, q in enumerate(base_queries[:count]):
        seed = hashlib.md5(f"{destination}{i}".encode()).hexdigest()[:8]
        images.append({
            "url": f"https://source.unsplash.com/800x500/?{q}&sig={seed}",
            "thumb": f"https://source.unsplash.com/400x250/?{q}&sig={seed}",
            "full": f"https://source.unsplash.com/1600x900/?{q}&sig={seed}",
            "alt": f"{destination} travel",
            "photographer": "Unsplash",
            "photographer_url": "https://unsplash.com",
            "source": "unsplash_free",
            "color": "#2c3e50"
        })
    return images


def get_place_image(place_name: str, destination: str) -> str:
    """Get a single image URL for a specific place."""
    query = f"{place_name} {destination}"
    encoded = query.replace(" ", "+")
    seed = hashlib.md5(query.encode()).hexdigest()[:8]

    api_key = Config.UNSPLASH_ACCESS_KEY
    if api_key:
        try:
            url = f"{UNSPLASH_URL}/search/photos"
            params = {"query": query, "per_page": 1, "orientation": "landscape"}
            headers = {"Authorization": f"Client-ID {api_key}"}
            r = requests.get(url, params=params, headers=headers, timeout=5)
            r.raise_for_status()
            data = r.json()
            if data.get("results"):
                return data["results"][0]["urls"]["regular"]
        except Exception:
            pass

    return f"https://source.unsplash.com/600x400/?{encoded}&sig={seed}"
