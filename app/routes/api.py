"""
API Routes - JSON endpoints for dynamic frontend
"""
from flask import Blueprint, request, jsonify
from app.services import (
    geocode_destination, get_destination_images, get_destination_insights,
    get_current_weather, get_forecast, get_attractions, get_nearby_hotels,
    get_nearby_restaurants, generate_itinerary, chat_with_ai,
    get_place_recommendations, analyze_trip_preferences, get_travel_tips,
    get_exchange_rates, convert_currency, get_popular_currencies,
    search_places, BookingLinks, get_enhanced_place_info,
    get_category_specific_places, get_restaurant_suggestions,
    get_travel_tips_for_place, get_place_nearby_info
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/destination/search")
def destination_search():
    q = request.args.get("q", "").strip()
    if not q or len(q) < 2:
        return jsonify({"results": []})

    try:
        results = search_places(q)
        return jsonify({"results": results[:8], "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/destination/info")
def destination_info():
    dest = request.args.get("destination", "").strip()
    if not dest:
        return jsonify({"error": "destination required"}), 400

    try:
        geo = geocode_destination(dest)
        images = get_destination_images(dest, 8)
        return jsonify({
            "geo": geo,
            "images": images,
            "success": True
        })
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/destination/insights")
def destination_insights():
    dest = request.args.get("destination", "").strip()
    if not dest:
        return jsonify({"error": "destination required"}), 400

    try:
        insights = get_destination_insights(dest)
        return jsonify({"insights": insights, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/weather/current")
def weather_current():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "city required"}), 400

    try:
        weather = get_current_weather(city)
        return jsonify({"weather": weather, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/weather/forecast")
def weather_forecast():
    city = request.args.get("city", "").strip()
    days = int(request.args.get("days", 5))
    if not city:
        return jsonify({"error": "city required"}), 400

    try:
        forecast = get_forecast(city, min(days, 5))
        return jsonify({"forecast": forecast, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/places/attractions")
def places_attractions():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    dest = request.args.get("destination", "")
    radius = request.args.get("radius", 10000, type=int)
    limit = request.args.get("limit", 20, type=int)

    if not lat or not lon:
        if dest:
            geo = geocode_destination(dest)
            if geo.get("found"):
                lat, lon = geo["lat"], geo["lon"]
            else:
                return jsonify({"error": "Location not found"}), 404
        else:
            return jsonify({"error": "lat/lon or destination required"}), 400

    try:
        attractions = get_attractions(lat, lon, radius, limit)
        return jsonify({"attractions": attractions, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/places/hotels")
def places_hotels():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    dest = request.args.get("destination", "")

    if not lat or not lon:
        if dest:
            geo = geocode_destination(dest)
            if geo.get("found"):
                lat, lon = geo["lat"], geo["lon"]
            else:
                return jsonify({"error": "Location not found"}), 404
        else:
            return jsonify({"error": "lat/lon required"}), 400

    try:
        hotels = get_nearby_hotels(lat, lon)
        return jsonify({"hotels": hotels, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/places/restaurants")
def places_restaurants():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    dest = request.args.get("destination", "")

    if not lat or not lon:
        if dest:
            geo = geocode_destination(dest)
            if geo.get("found"):
                lat, lon = geo["lat"], geo["lon"]
            else:
                return jsonify({"error": "Location not found"}), 404
        else:
            return jsonify({"error": "lat/lon required"}), 400

    try:
        restaurants = get_nearby_restaurants(lat, lon)
        return jsonify({"restaurants": restaurants, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/ai/itinerary", methods=["POST"])
def ai_itinerary():
    data = request.get_json()
    destination = data.get("destination", "").strip()
    days = int(data.get("days", 3))
    interests = data.get("interests", [])
    budget = data.get("budget", "mid-range")
    travelers = int(data.get("travelers", 2))

    if not destination:
        return jsonify({"error": "destination required"}), 400
    if days < 1 or days > 30:
        return jsonify({"error": "days must be 1-30"}), 400

    try:
        itinerary = generate_itinerary(destination, days, interests, budget, travelers)
        
        # Add coordinates to places in the itinerary
        itinerary = _enhance_itinerary_with_coordinates(itinerary, destination)
        
        return jsonify({"itinerary": itinerary, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


def _enhance_itinerary_with_coordinates(itinerary, destination):
    """Add lat/lon coordinates to places in the itinerary for place details functionality."""
    if not itinerary.get("days"):
        return itinerary
    
    # Get destination coordinates for context
    dest_geo = geocode_destination(destination)
    dest_lat = dest_geo.get("lat", 0)
    dest_lon = dest_geo.get("lon", 0)
    
    # Collect all unique places from the itinerary
    places = set()
    for day in itinerary["days"]:
        for period in ["morning", "afternoon", "evening"]:
            if day.get(period) and day[period].get("place"):
                places.add(day[period]["place"])
    
    # Geocode places and get their coordinates
    place_coords = {}
    for place in places:
        try:
            # Try to geocode the place with destination context
            geo = geocode_destination(f"{place}, {destination}")
            if geo.get("found"):
                place_coords[place] = {
                    "lat": geo["lat"],
                    "lon": geo["lon"]
                }
            else:
                # Fallback to destination coordinates
                place_coords[place] = {
                    "lat": dest_lat,
                    "lon": dest_lon
                }
        except Exception:
            # Fallback to destination coordinates
            place_coords[place] = {
                "lat": dest_lat,
                "lon": dest_lon
            }
    
    # Update the itinerary with coordinates
    for day in itinerary["days"]:
        for period in ["morning", "afternoon", "evening"]:
            if day.get(period) and day[period].get("place"):
                place = day[period]["place"]
                if place in place_coords:
                    day[period]["lat"] = place_coords[place]["lat"]
                    day[period]["lon"] = place_coords[place]["lon"]
    
    return itinerary


@api_bp.route("/ai/chat", methods=["POST"])
def ai_chat():
    data = request.get_json()
    messages = data.get("messages", [])
    destination = data.get("destination", "")

    if not messages:
        return jsonify({"error": "messages required"}), 400

    try:
        response = chat_with_ai(messages, destination)
        return jsonify({"response": response, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/ai/recommendations")
def ai_recommendations():
    dest = request.args.get("destination", "").strip()
    category = request.args.get("category", "tourist attractions")
    count = int(request.args.get("count", 10))

    if not dest:
        return jsonify({"error": "destination required"}), 400

    try:
        recs = get_place_recommendations(dest, category, count)
        return jsonify({"recommendations": recs, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/ai/tips")
def ai_tips():
    dest = request.args.get("destination", "").strip()
    tip_type = request.args.get("type", "general")

    if not dest:
        return jsonify({"error": "destination required"}), 400

    try:
        tips = get_travel_tips(dest, tip_type)
        return jsonify({"tips": tips, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/ai/parse-preferences", methods=["POST"])
def ai_parse_preferences():
    data = request.get_json()
    user_input = data.get("input", "")

    if not user_input:
        return jsonify({"error": "input required"}), 400

    try:
        prefs = analyze_trip_preferences(user_input)
        return jsonify({"preferences": prefs, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/currency/rates")
def currency_rates():
    base = request.args.get("base", "USD").upper()
    try:
        rates = get_exchange_rates(base)
        return jsonify(rates)
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/currency/convert")
def currency_convert():
    amount = request.args.get("amount", 1.0, type=float)
    from_c = request.args.get("from", "USD").upper()
    to_c = request.args.get("to", "EUR").upper()

    try:
        result = convert_currency(amount, from_c, to_c)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/currency/list")
def currency_list():
    return jsonify({"currencies": get_popular_currencies()})


@api_bp.route("/destination/full-data")
def destination_full_data():
    """Combined endpoint - get all destination data in one call."""
    dest = request.args.get("destination", "").strip()
    if not dest:
        return jsonify({"error": "destination required"}), 400

    try:
        geo = geocode_destination(dest)
        weather = get_current_weather(dest)
        images = get_destination_images(dest, 6)

        result = {
            "geo": geo,
            "weather": weather,
            "images": images,
            "success": True
        }

        if geo.get("found"):
            result["attractions"] = get_attractions(geo["lat"], geo["lon"], limit=10)

        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


# ============= BOOKING ENDPOINTS =============

@api_bp.route("/bookings/flights")
def bookings_flights():
    """Get flight booking links"""
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    departure = request.args.get("departure_date", "")
    return_date = request.args.get("return_date", "")
    
    if not origin or not destination:
        return jsonify({"error": "origin and destination required"}), 400
    
    try:
        links = BookingLinks.generate_flight_links(origin, destination, departure, return_date)
        return jsonify({"flights": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/trains")
def bookings_trains():
    """Get train booking links"""
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    departure = request.args.get("departure_date", "")
    
    if not origin or not destination:
        return jsonify({"error": "origin and destination required"}), 400
    
    try:
        links = BookingLinks.generate_train_links(origin, destination, departure)
        return jsonify({"trains": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/buses")
def bookings_buses():
    """Get bus booking links"""
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    departure = request.args.get("departure_date", "")
    
    if not origin or not destination:
        return jsonify({"error": "origin and destination required"}), 400
    
    try:
        links = BookingLinks.generate_bus_links(origin, destination, departure)
        return jsonify({"buses": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/hotels")
def bookings_hotels():
    """Get hotel booking links"""
    destination = request.args.get("destination", "").strip()
    check_in = request.args.get("check_in", "")
    check_out = request.args.get("check_out", "")
    guests = int(request.args.get("guests", 1))
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        links = BookingLinks.generate_hotel_links(destination, check_in, check_out, guests)
        return jsonify({"hotels": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/restaurants")
def bookings_restaurants():
    """Get restaurant booking/discovery links"""
    place = request.args.get("place", "").strip()
    cuisine = request.args.get("cuisine", "")
    
    if not place:
        return jsonify({"error": "place required"}), 400
    
    try:
        links = BookingLinks.generate_restaurant_links(place, cuisine)
        return jsonify({"restaurants": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/attractions")
def bookings_attractions():
    """Get attraction discovery links"""
    place = request.args.get("place", "").strip()
    
    if not place:
        return jsonify({"error": "place required"}), 400
    
    try:
        links = BookingLinks.generate_attraction_links(place)
        return jsonify({"attractions": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/transport")
def bookings_transport():
    """Get local transport information links"""
    destination = request.args.get("destination", "").strip()
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        links = BookingLinks.generate_transport_links(destination)
        return jsonify({"transport": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/insurance")
def bookings_insurance():
    """Get travel insurance links"""
    try:
        links = BookingLinks.generate_insurance_links()
        return jsonify({"insurance": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/visa")
def bookings_visa():
    """Get visa information links"""
    destination = request.args.get("destination", "").strip()
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        links = BookingLinks.generate_visa_links(destination)
        return jsonify({"visa": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/bookings/all")
def bookings_all():
    """Get all booking links in one call"""
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    departure = request.args.get("departure_date", "")
    return_date = request.args.get("return_date", "")
    check_in = request.args.get("check_in", "")
    check_out = request.args.get("check_out", "")
    guests = int(request.args.get("guests", 1))
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        links = BookingLinks.generate_all_booking_links(
            origin or destination, destination, departure, return_date,
            check_in, check_out, guests
        )
        return jsonify({"bookings": links, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


# ============= PLACE DETAILS & MAPS ENDPOINTS =============

@api_bp.route("/places/details")
def places_details():
    """Get enhanced place details with descriptions, images, etc."""
    place_name = request.args.get("place", "").strip()
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    xid = request.args.get("xid", "")
    
    if not place_name:
        return jsonify({"error": "place name required"}), 400
    
    try:
        details = get_enhanced_place_info(place_name, lat, lon, xid)
        return jsonify({"place_details": details, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/places/category")
def places_by_category():
    """Get places by category (restaurants, hotels, museums, etc.)"""
    category = request.args.get("category", "restaurants").strip()
    destination = request.args.get("destination", "").strip()
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    radius = int(request.args.get("radius", 5000))
    limit = int(request.args.get("limit", 10))
    
    if not lat or not lon:
        if destination:
            geo = geocode_destination(destination)
            if geo.get("found"):
                lat, lon = geo["lat"], geo["lon"]
            else:
                return jsonify({"error": "Location not found"}), 404
        else:
            return jsonify({"error": "lat/lon or destination required"}), 400
    
    try:
        places = get_category_specific_places(category, lat, lon, radius, limit)
        return jsonify({f"{category}": places, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/restaurants/suggestions")
def restaurant_suggestions():
    """Get restaurant suggestions by cuisine"""
    destination = request.args.get("destination", "").strip()
    cuisine = request.args.get("cuisine", "")
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        suggestions = get_restaurant_suggestions(destination, cuisine)
        return jsonify({"suggestions": suggestions, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/places/nearby")
def places_nearby():
    """Get all nearby places (restaurants, hotels, museums, etc.) for a location"""
    destination = request.args.get("destination", "").strip()
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    
    if not lat or not lon:
        if destination:
            geo = geocode_destination(destination)
            if geo.get("found"):
                lat, lon = geo["lat"], geo["lon"]
            else:
                return jsonify({"error": "Location not found"}), 404
        else:
            return jsonify({"error": "lat/lon or destination required"}), 400
    
    try:
        nearby = get_place_nearby_info(lat, lon, destination)
        return jsonify({"nearby": nearby, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/destination/travel-tips")
def destination_travel_tips():
    """Get comprehensive travel tips for a destination"""
    destination = request.args.get("destination", "").strip()
    
    if not destination:
        return jsonify({"error": "destination required"}), 400
    
    try:
        tips = get_travel_tips_for_place(destination)
        return jsonify({"travel_tips": tips, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/maps/day-plan")
def maps_day_plan():
    """Get map data for a day's itinerary with all places marked"""
    try:
        data = request.get_json()
        destination = data.get("destination", "").strip()
        places = data.get("places", [])  # List of place names/objects
        
        if not destination or not places:
            return jsonify({"error": "destination and places required"}), 400
        
        # Geocode destination for map center
        geo = geocode_destination(destination)
        if not geo.get("found"):
            return jsonify({"error": "Destination not found"}), 404
        
        # Prepare map data with all places marked
        map_data = {
            "center": {"lat": geo["lat"], "lon": geo["lon"]},
            "destination": destination,
            "places": [],
            "map_url": f"https://www.google.com/maps/search/{destination}"
        }
        
        # Add each place to map
        for i, place in enumerate(places, 1):
            if isinstance(place, dict):
                place_name = place.get("name", "")
                place_lat = place.get("lat")
                place_lon = place.get("lon")
            else:
                place_name = str(place)
                place_geo = geocode_destination(place_name)
                place_lat = place_geo.get("lat")
                place_lon = place_geo.get("lon")
            
            if place_lat and place_lon:
                map_data["places"].append({
                    "day_order": i,
                    "name": place_name,
                    "lat": place_lat,
                    "lon": place_lon,
                    "map_url": f"https://www.google.com/maps/search/{place_name}/@{place_lat},{place_lon},15z",
                    "directions_url": f"https://www.google.com/maps/dir/{geo['lat']},{geo['lon']}/{place_lat},{place_lon}/"
                })
        
        return jsonify({"map_data": map_data, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@api_bp.route("/maps/navigation")
def maps_navigation():
    """Get navigation URLs for places"""
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    
    if not origin or not destination:
        return jsonify({"error": "origin and destination required"}), 400
    
    try:
        nav_data = {
            "google_maps": f"https://www.google.com/maps/dir/{origin}/{destination}/",
            "apple_maps": f"https://maps.apple.com/?daddr={destination}",
            "waze": f"https://waze.com/ul?navigate=yes&ll={destination}"
        }
        return jsonify({"navigation": nav_data, "success": True})
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500
