"""
Booking Service - Integration with FREE booking platforms
Generates redirect links to various booking services
NO API KEYS REQUIRED - Uses direct URL generation
"""
from datetime import datetime, timedelta
import urllib.parse


class BookingLinks:
    """Generate booking redirect links for flights, trains, buses, hotels, restaurants"""

    @staticmethod
    def generate_flight_links(origin: str, destination: str, departure_date: str = None, return_date: str = None):
        """Generate flight booking links - redirects only, no API calls"""
        if not departure_date:
            departure_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        links = {}
        
        # Skyscanner
        origin_code = origin[:3].upper() if len(origin) >= 3 else origin.upper()
        dest_code = destination[:3].upper() if len(destination) >= 3 else destination.upper()
        
        skyscanner_url = f"https://www.skyscanner.com/transport/flights/{origin_code}/{dest_code}/{departure_date}/"
        if return_date:
            skyscanner_url += f"{return_date}/"
        links["skyscanner"] = {
            "name": "✈️ Skyscanner",
            "url": skyscanner_url,
            "description": "Compare flights from multiple airlines"
        }
        
        # Google Flights
        google_flights = f"https://www.google.com/travel/flights?q=flights%20from%20{origin}%20to%20{destination}"
        links["google_flights"] = {
            "name": "🔍 Google Flights",
            "url": google_flights,
            "description": "Search and compare flight prices"
        }
        
        # Kayak
        kayak_url = f"https://www.kayak.com/flights/{origin_code}-{dest_code}/{departure_date}"
        if return_date:
            kayak_url += f"/{return_date}"
        links["kayak"] = {
            "name": "🛫 Kayak",
            "url": kayak_url,
            "description": "Find cheap flights"
        }
        
        # Expedia
        links["expedia"] = {
            "name": "🌍 Expedia",
            "url": f"https://www.expedia.com/Flights-Search?trip=roundtrip&leg1=from:{origin},to:{destination},departure:{departure_date}",
            "description": "Book flights + hotels together"
        }
        
        # Travala
        links["travala"] = {
            "name": "🎫 Travala",
            "url": f"https://www.travala.com/?s={destination}",
            "description": "Crypto-friendly booking platform"
        }
        
        return links

    @staticmethod
    def generate_train_links(origin: str, destination: str, departure_date: str = None):
        """Generate train booking links"""
        if not departure_date:
            departure_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        links = {}
        
        # Trainline
        trainline_url = f"https://www.thetrainline.com/search?from=any&to=any&outwardDate={departure_date}"
        links["trainline"] = {
            "name": "🚂 Trainline",
            "url": trainline_url,
            "description": "European train tickets"
        }
        
        # Rome2rio
        rome2rio_url = f"https://rome2rio.com/{urllib.parse.quote(origin)}/{urllib.parse.quote(destination)}"
        links["rome2rio"] = {
            "name": "🗺️ Rome2rio",
            "url": rome2rio_url,
            "description": "All transport options in one place"
        }
        
        # 12go Asia
        links["12go"] = {
            "name": "🌏 12Go Asia",
            "url": f"https://12go.asia/?s={destination}",
            "description": "Asian train, bus & flight tickets"
        }
        
        # Busbud
        links["busbud"] = {
            "name": "🚌 Busbud",
            "url": f"https://www.busbud.com",
            "description": "International buses & trains"
        }
        
        return links

    @staticmethod
    def generate_bus_links(origin: str, destination: str, departure_date: str = None):
        """Generate bus booking links"""
        if not departure_date:
            departure_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        
        links = {}
        
        # FlixBus
        links["flixbus"] = {
            "name": "🚌 FlixBus",
            "url": f"https://www.flixbus.com/bus-routes/buses-from-{origin}-to-{destination}",
            "description": "Affordable European buses"
        }
        
        # BlaBlaCar
        blacar_url = f"https://www.blablacar.com/search?from={urllib.parse.quote(origin)}&to={urllib.parse.quote(destination)}&date={departure_date}&sort_preference=departure_asc"
        links["blablacar"] = {
            "name": "🚗 BlaBlaCar",
            "url": blacar_url,
            "description": "Carpooling & long-distance rides"
        }
        
        # Busbud
        links["busbud"] = {
            "name": "🎫 Busbud",
            "url": f"https://www.busbud.com/en/search?search_param={urllib.parse.quote(origin)}%20to%20{urllib.parse.quote(destination)}",
            "description": "Compare bus prices worldwide"
        }
        
        # GoAir/Greyhound
        links["greyhound"] = {
            "name": "🛣️ Greyhound",
            "url": f"https://www.greyhound.com",
            "description": "North American bus lines"
        }
        
        return links

    @staticmethod
    def generate_hotel_links(destination: str, check_in: str = None, check_out: str = None, guests: int = 1):
        """Generate hotel booking links"""
        if not check_in:
            check_in = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        if not check_out:
            check_out = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
        
        links = {}
        
        # Booking.com
        booking_url = f"https://www.booking.com/searchresults.html?ss={urllib.parse.quote(destination)}&checkin={check_in}&checkout={check_out}&nshp={guests}"
        links["booking"] = {
            "name": "🏨 Booking.com",
            "url": booking_url,
            "description": "Largest hotel booking platform"
        }
        
        # Airbnb
        links["airbnb"] = {
            "name": "🏠 Airbnb",
            "url": f"https://www.airbnb.com/s/{urllib.parse.quote(destination)}/homes?checkin={check_in}&checkout={check_out}",
            "description": "Apartments & homes worldwide"
        }
        
        # Hotels.com
        hotels_url = f"https://www.hotels.com/Hotel-Search?query={urllib.parse.quote(destination)}&chkin={check_in}&chkout={check_out}"
        links["hotels"] = {
            "name": "🏩 Hotels.com",
            "url": hotels_url,
            "description": "Hotel deals with cashback"
        }
        
        # Agoda
        agoda_url = f"https://www.agoda.com/search?ss={urllib.parse.quote(destination)}&checkIn={check_in}&checkOut={check_out}"
        links["agoda"] = {
            "name": "🌏 Agoda",
            "url": agoda_url,
            "description": "Asia-Pacific hotel deals"
        }
        
        # Hostelworld
        links["hostelworld"] = {
            "name": "🏘️ Hostelworld",
            "url": f"https://www.hostelworld.com/search?query={urllib.parse.quote(destination)}",
            "description": "Budget hostels worldwide"
        }
        
        # Expedia Hotels
        links["expedia_hotels"] = {
            "name": "✈️ Expedia Hotels",
            "url": f"https://www.expedia.com/Hotel-Search?location={urllib.parse.quote(destination)}&startDate={check_in}&endDate={check_out}",
            "description": "Hotels + flights packages"
        }
        
        return links

    @staticmethod
    def generate_restaurant_links(place: str, cuisine: str = None):
        """Generate restaurant discovery links"""
        links = {}
        
        search_query = f"{cuisine} restaurants in {place}" if cuisine else f"restaurants in {place}"
        
        # TripAdvisor
        links["tripadvisor"] = {
            "name": "✨ TripAdvisor",
            "url": f"https://www.tripadvisor.com/Search?q={urllib.parse.quote(search_query)}",
            "description": "Restaurant reviews & ratings"
        }
        
        # Google Maps
        links["google_maps"] = {
            "name": "📍 Google Maps",
            "url": f"https://www.google.com/maps/search/{urllib.parse.quote(search_query)}/",
            "description": "Find & navigate to restaurants"
        }
        
        # Yelp
        links["yelp"] = {
            "name": "🍴 Yelp",
            "url": f"https://www.yelp.com/search?find_desc=Restaurants&find_loc={urllib.parse.quote(place)}",
            "description": "Local business reviews"
        }
        
        # Michelin Guide
        links["michelin"] = {
            "name": "⭐ Michelin",
            "url": f"https://guide.michelin.com/us/en/search?q={urllib.parse.quote(place)}",
            "description": "Michelin-starred restaurants"
        }
        
        # Zomato
        links["zomato"] = {
            "name": "🍽️ Zomato",
            "url": f"https://www.zomato.com/search?q={urllib.parse.quote(search_query)}",
            "description": "Food delivery & reservations"
        }
        
        return links

    @staticmethod
    def generate_attraction_links(place: str):
        """Generate attraction discovery links"""
        links = {}
        
        # Google Maps
        links["google_maps"] = {
            "name": "📍 Google Maps",
            "url": f"https://www.google.com/maps/search/attractions+in+{urllib.parse.quote(place)}/",
            "description": "Find attractions & navigate"
        }
        
        # TripAdvisor
        links["tripadvisor"] = {
            "name": "✨ TripAdvisor",
            "url": f"https://www.tripadvisor.com/Search?q={urllib.parse.quote(place)}+attractions",
            "description": "Top attractions & reviews"
        }
        
        # Wikipedia
        links["wikipedia"] = {
            "name": "📚 Wikipedia",
            "url": f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(place)}&format=json",
            "description": "Historical & cultural info"
        }
        
        # Viator
        links["viator"] = {
            "name": "🎫 Viator",
            "url": f"https://www.viator.com/search?q={urllib.parse.quote(place)}",
            "description": "Guided tours & experiences"
        }
        
        # GetYourGuide
        links["getyourguide"] = {
            "name": "🗽 GetYourGuide",
            "url": f"https://www.getyourguide.com/search?q={urllib.parse.quote(place)}",
            "description": "Tours, attractions & activities"
        }
        
        return links

    @staticmethod
    def generate_transport_links(destination: str):
        """Generate local transport info links"""
        links = {}
        
        # Google Maps
        links["google_maps"] = {
            "name": "📍 Public Transport",
            "url": f"https://www.google.com/maps/search/public+transport+in+{urllib.parse.quote(destination)}/",
            "description": "Local transport options"
        }
        
        # Citymapper
        links["citymapper"] = {
            "name": "🚇 Citymapper",
            "url": f"https://citymapper.com/",
            "description": "Real-time public transport"
        }
        
        # Uber/Lyft
        links["uber"] = {
            "name": "🚕 Uber",
            "url": f"https://www.uber.com/",
            "description": "Ride-sharing service"
        }
        
        return links

    @staticmethod
    def generate_insurance_links():
        """Generate travel insurance links"""
        return {
            "world_nomads": {
                "name": "🛡️ World Nomads",
                "url": "https://www.worldnomads.com/travel-insurance",
                "description": "Travel insurance for adventures"
            },
            "safety_wing": {
                "name": "✈️ SafetyWing",
                "url": "https://www.safetywing.com/",
                "description": "Affordable travel insurance"
            },
            "cover_genius": {
                "name": "📋 CoverGenius",
                "url": "https://www.covergenius.com/",
                "description": "Travel & mobility insurance"
            },
            "generali": {
                "name": "🏢 Generali",
                "url": "https://www.generali.com/",
                "description": "Full coverage insurance"
            }
        }

    @staticmethod
    def generate_visa_links(destination: str):
        """Generate visa information links"""
        return {
            "timatic": {
                "name": "📄 iVisa",
                "url": f"https://www.ivisa.com/?destination={urllib.parse.quote(destination)}",
                "description": "Visa requirements & e-visa services"
            },
            "wikivoyage": {
                "name": "🗺️ Wikivoyage",
                "url": f"https://en.wikivoyage.org/wiki/{urllib.parse.quote(destination)}",
                "description": "Travel guide with visa info"
            },
            "travel_state": {
                "name": "🇺🇸 US State Dept",
                "url": "https://travel.state.gov/content/travel/en/international-travel/International-Travel-Country-Information-Pages.html",
                "description": "Official travel advisories"
            },
            "gov_uk": {
                "name": "🇬🇧 UK Foreign Office",
                "url": "https://www.gov.uk/foreign-travel-advice",
                "description": "Travel advisories & guidance"
            }
        }

    @staticmethod
    def generate_all_booking_links(origin: str, destination: str, departure_date: str, 
                                   return_date: str = None, check_in: str = None, 
                                   check_out: str = None, guests: int = 1):
        """Generate complete booking package"""
        return {
            "flights": BookingLinks.generate_flight_links(origin, destination, departure_date, return_date),
            "trains": BookingLinks.generate_train_links(origin, destination, departure_date),
            "buses": BookingLinks.generate_bus_links(origin, destination, departure_date),
            "hotels": BookingLinks.generate_hotel_links(destination, check_in, check_out, guests),
            "restaurants": BookingLinks.generate_restaurant_links(destination),
            "attractions": BookingLinks.generate_attraction_links(destination),
            "transport": BookingLinks.generate_transport_links(destination),
            "insurance": BookingLinks.generate_insurance_links(),
            "visa": BookingLinks.generate_visa_links(destination)
        }
