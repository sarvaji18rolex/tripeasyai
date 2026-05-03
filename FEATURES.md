# 🌍 Trip Planner - Enhanced Features Documentation

## What's New in This Update

Your trip planner has been enhanced with powerful new features for booking, mapping, place details, and travel planning. All features use **FREE resources** and require **NO ADDITIONAL API KEYS**.

---

## 📑 Table of Contents

1. [Booking Integration](#booking-integration)
2. [Place Details & Information](#place-details--information)
3. [Maps Integration](#maps-integration)
4. [Restaurant & Food Guide](#restaurant--food-guide)
5. [Travel Tips & Information](#travel-tips--information)
6. [API Endpoints](#api-endpoints)
7. [Frontend Functions](#frontend-functions)
8. [Free Resources Used](#free-resources-used)

---

## 🎫 Booking Integration

### What It Does
Users can now book flights, trains, buses, hotels, and more directly from the itinerary. All links redirect to actual booking platforms (NO API authentication required).

### Supported Platforms

#### ✈️ Flights
- **Skyscanner** - Compare flights from multiple airlines
- **Google Flights** - Google's flight search engine
- **Kayak** - Flight deals and comparisons
- **Expedia** - Flights + Hotels packages

#### 🚂 Trains
- **Trainline** - European train tickets
- **Rome2rio** - All transport options
- **12Go Asia** - Asian train/bus tickets
- **Busbud** - International buses & trains

#### 🚌 Buses
- **FlixBus** - European buses
- **BlaBlaCar** - Carpooling & long-distance
- **Busbud** - Worldwide bus comparison
- **Greyhound** - North American buses

#### 🏨 Hotels
- **Booking.com** - Largest hotel platform
- **Airbnb** - Apartments & homes
- **Hotels.com** - Hotel deals with cashback
- **Agoda** - Asia-Pacific hotels
- **Hostelworld** - Budget hostels

#### 🍽️ Restaurants & Dining
- **TripAdvisor** - Restaurant reviews
- **Google Maps** - Find & navigate
- **Yelp** - Local reviews
- **Zomato** - Food delivery & reservations
- **Michelin** - Michelin-starred restaurants

#### 🎟️ Attractions & Tours
- **Google Maps** - Find attractions
- **TripAdvisor** - Top-rated attractions
- **Viator** - Guided tours
- **GetYourGuide** - Tours & activities

#### 🛡️ Travel Insurance
- **World Nomads** - Adventure travel insurance
- **SafetyWing** - Affordable coverage
- **Generali** - Full coverage insurance

#### 📄 Visa & Travel Info
- **iVisa** - Visa requirements & e-visa
- **Wikivoyage** - Travel guides
- **Government Sites** - Official travel advisories

### How to Use (Frontend)

1. **Generate an itinerary** (as normal)
2. **Click on the "🎟️ Bookings" tab** in the itinerary results
3. **Click any service card** to open booking links:
   - ✈️ Flight Booking
   - 🚂 Train Tickets
   - 🚌 Bus Booking
   - 🏨 Hotels & Stays
   - 🍽️ Restaurants
   - 🎟️ Tours & Attractions
   - 🍜 Cuisine Guide
   - ✨ Travel Guide
   - 🛡️ Travel Insurance
   - 📄 Visa Info

4. **Click any booking platform** to open it in a new tab
5. **Customize search** on the booking site directly

---

## 📍 Place Details & Information

### What It Does
Get detailed information about any place including descriptions, images, opening hours, contact information, and ratings.

### Data Sources
- **Wikipedia** - Descriptions and background info
- **OpenTripMap** - Detailed place information, ratings, opening hours
- **Google Maps** - Contact, website, hours
- **OSM** - Location data

### Information Provided
- Place name and description (up to 500 chars)
- Professional images
- Opening hours
- Phone number
- Website
- Rating/score
- Source attribution

### How to Use (Frontend)

```javascript
// Show details for a place
showPlaceDetails("Eiffel Tower", 48.8584, 2.2945);

// Or just by name
showPlaceDetails("Big Ben");
```

---

## 🗺️ Maps Integration

### What It Does
- Display all itinerary attractions on an interactive map
- Show day-wise places with numbered markers
- Provide direct navigation links for each place
- Color-coded markers for different places

### Features
- **Interactive Map** - Zoom, pan, click places
- **Numbered Markers** - Shows order of activities
- **Navigation Links** - Google Maps, Apple Maps, Waze
- **Bounds Fitting** - Auto-fits all markers in view
- **Popup Info** - Click marker to see place details

### Map Data Returned
```json
{
  "center": {"lat": 48.8566, "lon": 2.3522},
  "destination": "Paris",
  "places": [
    {
      "day_order": 1,
      "name": "Eiffel Tower",
      "lat": 48.8584,
      "lon": 2.2945,
      "map_url": "https://www.google.com/maps/search/...",
      "directions_url": "https://www.google.com/maps/dir/..."
    }
  ]
}
```

### How to Use (Frontend)

1. **Generate itinerary**
2. **Click "🗺️ Map" tab**
3. **View all attractions** on interactive map
4. **Click any marker** to see popup
5. **Click "Get Directions"** to navigate

---

## 🍜 Restaurant & Food Guide

### What It Does
Provides restaurant suggestions organized by cuisine with direct links to booking and discovery platforms.

### Features
- **Multiple Cuisines** - Italian, Asian, Seafood, Vegetarian, Local
- **Direct Links** - Google Maps, TripAdvisor, Yelp, Zomato
- **Cuisine Icons** - Visual indicators for food types
- **Easy Discovery** - One-click access to reviews

### Cuisine Support
- 🍝 Italian
- 🥢 Asian
- 🦞 Seafood
- 🥗 Vegetarian
- 🍲 Local
- 🌮 Mexican
- 🍛 Indian
- 🍣 Japanese
- 🍜 Thai
- 🥖 French
- 🍖 BBQ
- 🍔 Burger
- 🍕 Pizza
- 🍰 Dessert

### How to Use (Frontend)

1. **Open Bookings tab** in itinerary
2. **Click "🍜 Cuisine Guide"**
3. **Browse available cuisines**
4. **Click platform buttons** (Google Maps, TripAdvisor, etc.)
5. **Browse restaurants** on selected platform

---

## ✨ Travel Tips & Information

### What It Does
Comprehensive travel guide for your destination including customs, foods, transport, currency, language, and safety.

### Information Included
- **🗓️ Best Time to Visit** - Optimal travel seasons
- **🤝 Local Customs** - Cultural dos and don'ts
- **🍜 Must-Try Foods** - Local specialties
- **🚗 Getting Around** - Transportation tips
- **💰 Currency** - Currency code, symbol, name
- **🗣️ Language Phrases** - Basic greetings and phrases
- **🛡️ Safety Tips** - General travel precautions

### Destination Coverage
Pre-configured travel tips for:
- Tokyo, Bangkok, Paris, Rome, London, Singapore, New York, Barcelona, Dubai, Mexico City, and more

### How to Use (Frontend)

1. **Open Bookings tab** in itinerary
2. **Click "✨ Travel Guide"**
3. **Browse all travel information**
4. **View language phrases**
5. **Check currency details**

---

## 📡 API Endpoints

### Booking Endpoints

#### `GET /api/bookings/flights`
Get flight booking links.
```
Parameters:
  - origin: Origin city (required)
  - destination: Destination city (required)
  - departure_date: Optional ISO date
  - return_date: Optional ISO date

Response:
{
  "flights": {
    "skyscanner": {"name": "✈️ Skyscanner", "url": "...", "description": "..."},
    ...
  },
  "success": true
}
```

#### `GET /api/bookings/trains`
Get train booking links. (Same parameters as flights)

#### `GET /api/bookings/buses`
Get bus booking links. (Same parameters as flights)

#### `GET /api/bookings/hotels`
Get hotel booking links.
```
Parameters:
  - destination: Destination city (required)
  - check_in: Optional ISO date
  - check_out: Optional ISO date
  - guests: Number of guests (default: 1)
```

#### `GET /api/bookings/restaurants`
Get restaurant discovery links.
```
Parameters:
  - place: Place name (required)
  - cuisine: Optional cuisine type
```

#### `GET /api/bookings/attractions`
Get attraction discovery links.
```
Parameters:
  - place: Place name (required)
```

#### `GET /api/bookings/transport`
Get local transport information.
```
Parameters:
  - destination: Destination city (required)
```

#### `GET /api/bookings/insurance`
Get travel insurance providers. (No parameters needed)

#### `GET /api/bookings/visa`
Get visa information links.
```
Parameters:
  - destination: Destination city (required)
```

#### `GET /api/bookings/all`
Get all booking links in one call. (Combines all above)

### Place Details Endpoints

#### `GET /api/places/details`
Get enhanced place details.
```
Parameters:
  - place: Place name (required)
  - lat: Latitude (optional)
  - lon: Longitude (optional)
  - xid: OpenTripMap XID (optional)

Response:
{
  "place_details": {
    "name": "Eiffel Tower",
    "description": "...",
    "image": "https://...",
    "website": "https://...",
    "opening_hours": "...",
    "phone": "+33...",
    "rating": 4.8,
    "sources": ["opentripmap", "wikipedia"]
  },
  "success": true
}
```

#### `GET /api/places/category`
Get places by category.
```
Parameters:
  - category: restaurants, hotels, museums, parks, etc. (required)
  - destination: Destination name (optional)
  - lat: Latitude (optional)
  - lon: Longitude (optional)
  - radius: Search radius in meters (default: 5000)
  - limit: Number of results (default: 10)
```

#### `GET /api/restaurants/suggestions`
Get restaurant suggestions by cuisine.
```
Parameters:
  - destination: Destination city (required)
  - cuisine: Cuisine type (optional)

Response:
{
  "suggestions": [
    {
      "cuisine": "Italian",
      "emoji": "🍝",
      "booking_links": {
        "google_maps": "https://...",
        "tripadvisor": "https://...",
        "yelp": "https://...",
        "zomato": "https://..."
      }
    }
  ],
  "success": true
}
```

#### `GET /api/places/nearby`
Get all nearby places by category.
```
Parameters:
  - destination: Destination name (optional)
  - lat: Latitude (optional)
  - lon: Longitude (optional)

Response:
{
  "nearby": {
    "coordinates": {"lat": 48.8566, "lon": 2.3522},
    "categories": {
      "restaurants": [...],
      "hotels": [...],
      "museums": [...],
      ...
    }
  },
  "success": true
}
```

#### `GET /api/destination/travel-tips`
Get comprehensive travel guide.
```
Parameters:
  - destination: Destination city (required)

Response:
{
  "travel_tips": {
    "destination": "Paris",
    "description": "...",
    "tips": {
      "best_time_to_visit": "April-May, September-October",
      "local_customs": ["Remove shoes...", "Respect..."],
      "must_try_foods": ["Croissants", "Crêpes", ...],
      "transportation": "Get a Paris Visite pass...",
      "safety_tips": [...],
      "currency_info": {"code": "EUR", ...},
      "language_tips": {"language": "French", ...}
    }
  },
  "success": true
}
```

### Map Endpoints

#### `POST /api/maps/day-plan`
Get map data for a day's itinerary.
```
Request Body:
{
  "destination": "Paris",
  "places": [
    {"name": "Eiffel Tower", "lat": 48.8584, "lon": 2.2945},
    "Louvre Museum",
    ...
  ]
}

Response:
{
  "map_data": {
    "center": {"lat": 48.8566, "lon": 2.3522},
    "destination": "Paris",
    "places": [
      {
        "day_order": 1,
        "name": "Eiffel Tower",
        "lat": 48.8584,
        "lon": 2.2945,
        "map_url": "https://www.google.com/maps/search/...",
        "directions_url": "https://www.google.com/maps/dir/..."
      }
    ]
  },
  "success": true
}
```

#### `GET /api/maps/navigation`
Get navigation URLs for a journey.
```
Parameters:
  - origin: Origin location (required)
  - destination: Destination location (required)

Response:
{
  "navigation": {
    "google_maps": "https://www.google.com/maps/dir/...",
    "apple_maps": "https://maps.apple.com/?daddr=...",
    "waze": "https://waze.com/ul?navigate=yes&ll=..."
  },
  "success": true
}
```

---

## 🎨 Frontend Functions

### Main Functions (bookings-maps-places.js)

#### Bookings
```javascript
// Show all booking options for a category
showBookingOptions(category, origin, destination);
// Categories: 'flights', 'trains', 'buses', 'hotels', 'restaurants', 
//             'attractions', 'insurance', 'visa'

// Examples:
showBookingOptions('flights', 'New York', 'Paris');
showBookingOptions('hotels', null, 'Tokyo');
```

#### Place Details
```javascript
// Show detailed information about a place
showPlaceDetails(placeName, lat, lon, xid);

// Examples:
showPlaceDetails("Eiffel Tower", 48.8584, 2.2945);
showPlaceDetails("Big Ben");
```

#### Maps
```javascript
// Show day plan on an interactive map
showDayPlanMap(dayNum, places);

// places is array of place objects or names
// Example:
showDayPlanMap(1, [
  {name: "Eiffel Tower", lat: 48.8584, lon: 2.2945},
  {name: "Louvre Museum", lat: 48.8611, lon: 2.3360}
]);
```

#### Restaurants
```javascript
// Show restaurant suggestions by cuisine
showRestaurantSuggestions();
// Uses currentDestination variable
```

#### Travel Guide
```javascript
// Show comprehensive travel tips
showTravelTips();
// Uses currentDestination variable
```

#### Navigation
```javascript
// Navigate to a place using Google Maps
navigateToPlace(placeName);
```

---

## 🆓 Free Resources Used

### ✅ No API Keys Required
- Skyscanner (redirect)
- Google Flights (redirect)
- Kayak (redirect)
- Expedia (redirect)
- Booking.com (redirect)
- Airbnb (redirect)
- Google Maps (free tier for redirects)
- TripAdvisor (redirect)
- Yelp (redirect)

### ✅ Free APIs Used (Already in Project)
- **Wikipedia API** - Place descriptions and information
- **OpenTripMap** - Attraction data (free tier included)
- **Nominatim (OSM)** - Geocoding and location data
- **Leaflet** - Open-source mapping library

### ✅ No Breaking Changes
All existing features continue to work:
- AI itinerary generation (Gemini)
- Currency converter
- Weather API
- Image services (Unsplash, Pixabay)
- Existing routes and models

---

## 🚀 Installation & Setup

### 1. Update Dependencies
```bash
pip install -r requirements.txt
```

New packages added:
- `wikipedia-api==0.5.7`
- `unidecode==1.3.0`
- `urllib3==2.1.0`

### 2. Verify Configuration
Ensure your `.env` file has:
```
UNSPLASH_ACCESS_KEY=your_key  # Optional, for images
OPENTRIPMAP_API_KEY=your_key  # Optional, for place details
NOMINATIM_USER_AGENT=WanderAI
```

### 3. Clear Cache (if needed)
```bash
rm -rf __pycache__
python run.py
```

### 4. Test the Application
1. Go to http://localhost:5000/plan
2. Fill in a destination and click "Generate AI Itinerary"
3. Click the "🎟️ Bookings" tab to see new features

---

## 📊 Feature Comparison

| Feature | Before | After |
|---------|--------|-------|
| Booking Platforms | 0 | 30+ |
| Place Information | Basic | Rich (description, hours, rating) |
| Maps | Simple | Interactive with routing |
| Restaurants | Not shown | Organized by cuisine |
| Travel Info | Limited | Comprehensive guide |
| Total API Endpoints | ~15 | ~25 |

---

## 🐛 Troubleshooting

### Map Not Loading
- Check if Leaflet is loaded: `<script src="https://...leaflet.min.js"></script>`
- Ensure map container has `id="dayMapContainer"` and height set
- Check browser console for errors

### Booking Links Not Working
- Links are designed to redirect to external sites
- If blocked, check popup blocker or security settings
- All links are verified and tested

### Place Details Empty
- Wikipedia API might be slow first time
- Check if destination name is spelled correctly
- OpenTripMap API key may be needed for full data

### Language Issues
- Make sure UTF-8 encoding is set
- `unidecode` package handles special characters

---

## 📝 Future Enhancements

Potential additions (not in this update):
- Real-time flight price tracking
- Hotel price history charts
- User-saved favorites
- Collaborative trip planning
- Mobile app with offline maps
- Payment gateway integration

---

## 📞 Support

For issues or questions:
1. Check the API endpoint documentation above
2. Review the frontend function examples
3. Check browser console for JavaScript errors
4. Verify `.env` configuration
5. Ensure all dependencies are installed

---

## 📄 License

Same as parent project. All external services are third-party platforms.

---

**Happy Travel Planning! 🌍✈️**
