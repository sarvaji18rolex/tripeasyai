"""
Gemini AI Service - Core intelligence for trip planning
Uses Google's FREE Gemini API for NLP and recommendations
"""
import json
import re
import google.generativeai as genai
from config import Config


def _get_model():
    genai.configure(api_key=Config.GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-2.5-flash")


def generate_itinerary(destination: str, days: int, interests: list, budget: str, travelers: int) -> dict:
    """Generate a complete day-by-day itinerary using Gemini AI."""
    model = _get_model()

    interests_str = ", ".join(interests) if interests else "general sightseeing"
    prompt = f"""
You are an expert travel planner. Create a detailed {days}-day trip itinerary for {destination}.

Trip Details:
- Destination: {destination}
- Duration: {days} days
- Interests: {interests_str}
- Budget: {budget}
- Number of travelers: {travelers}

Return a JSON object with this exact structure:
{{
  "destination": "{destination}",
  "summary": "2-3 sentence trip overview",
  "best_time_to_visit": "month range",
  "local_language": "language name",
  "currency": "currency name and code",
  "timezone": "timezone",
  "emergency_numbers": {{"police": "xxx", "ambulance": "xxx", "tourist_helpline": "xxx"}},
  "days": [
    {{
      "day": 1,
      "theme": "Day theme/title",
      "morning": {{
        "time": "8:00 AM - 12:00 PM",
        "activities": ["activity 1", "activity 2"],
        "place": "main place name",
        "tips": "practical tip",
        "estimated_cost": "$XX"
      }},
      "afternoon": {{
        "time": "12:00 PM - 6:00 PM",
        "activities": ["activity 1", "activity 2"],
        "place": "main place name",
        "tips": "practical tip",
        "estimated_cost": "$XX"
      }},
      "evening": {{
        "time": "6:00 PM - 10:00 PM",
        "activities": ["activity 1", "activity 2"],
        "place": "main place name",
        "tips": "practical tip",
        "estimated_cost": "$XX"
      }},
      "meals": {{
        "breakfast": "restaurant/food recommendation",
        "lunch": "restaurant/food recommendation",
        "dinner": "restaurant/food recommendation"
      }},
      "transport": "how to get around this day",
      "daily_budget": "$XX-$XX"
    }}
  ],
  "total_budget_estimate": {{
    "accommodation": "$XX-$XX per night",
    "food": "$XX-$XX per day",
    "activities": "$XX-$XX per day",
    "transport": "$XX-$XX total",
    "total": "$XX-$XX for {days} days"
  }},
  "packing_list": ["item1", "item2", "item3"],
  "cultural_tips": ["tip1", "tip2", "tip3"],
  "must_try_foods": ["food1", "food2", "food3"],
  "safety_tips": ["tip1", "tip2"]
}}

Return ONLY valid JSON, no markdown, no extra text.
"""

    response = model.generate_content(prompt)
    text = response.text.strip()
    # Clean up any markdown code fences
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)


def get_destination_insights(destination: str) -> dict:
    """Get rich insights about a destination."""
    model = _get_model()
    prompt = f"""
Provide comprehensive travel insights for {destination} as JSON:
{{
  "overview": "3-4 sentence description",
  "highlights": ["top 5 highlights"],
  "neighborhoods": [
    {{"name": "neighborhood", "vibe": "description", "best_for": "type of traveler"}}
  ],
  "hidden_gems": ["5 lesser-known spots"],
  "local_customs": ["5 important customs"],
  "transport_tips": ["4 transport tips"],
  "visa_info": "general visa information",
  "health_tips": ["3 health/safety tips"],
  "best_months": ["month1", "month2"],
  "avoid_months": ["month1"],
  "avg_temperature": {{"summer": "XX°C", "winter": "XX°C"}},
  "languages_spoken": ["language1", "language2"],
  "popular_areas": [
    {{"name": "area", "description": "brief description"}}
  ]
}}
Return ONLY valid JSON.
"""
    response = model.generate_content(prompt)
    text = response.text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)


def chat_with_ai(messages: list, destination: str = "") -> str:
    """Chat with AI travel assistant."""
    model = _get_model()
    system = f"""You are an expert travel assistant and trip planner. 
You have deep knowledge about destinations worldwide including {destination if destination else 'all destinations'}.
Be helpful, specific, and give actionable travel advice. Keep responses concise but informative.
Format with bullet points when listing items. Use emojis sparingly for key points."""

    history = []
    for msg in messages[:-1]:
        history.append({"role": msg["role"], "parts": [msg["content"]]})

    chat = model.start_chat(history=history)
    response = chat.send_message(
        system + "\n\nUser: " + messages[-1]["content"] if not history else messages[-1]["content"]
    )
    return response.text


def get_place_recommendations(destination: str, category: str, count: int = 10) -> list:
    """Get AI-powered place recommendations by category."""
    model = _get_model()
    prompt = f"""
List the top {count} {category} in {destination}. Return as JSON array:
[
  {{
    "name": "place name",
    "description": "2 sentence description",
    "why_visit": "one compelling reason",
    "best_time": "morning/afternoon/evening",
    "duration": "1-2 hours",
    "price_range": "free/$/$$/$$$/$$$$",
    "rating": 4.5,
    "tags": ["tag1", "tag2"],
    "neighborhood": "area name",
    "tips": "practical tip"
  }}
]
Return ONLY valid JSON array.
"""
    response = model.generate_content(prompt)
    text = response.text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)


def analyze_trip_preferences(user_input: str) -> dict:
    """Extract trip preferences from natural language input."""
    model = _get_model()
    prompt = f"""
Extract travel preferences from this text: "{user_input}"

Return JSON:
{{
  "destination": "extracted destination or null",
  "days": number or null,
  "budget": "budget or backpacker/mid-range/luxury",
  "interests": ["interest1", "interest2"],
  "travel_style": "adventure/relaxed/cultural/food/luxury",
  "group_type": "solo/couple/family/friends",
  "special_requirements": ["any special needs mentioned"]
}}
Return ONLY valid JSON.
"""
    response = model.generate_content(prompt)
    text = response.text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)


def get_travel_tips(destination: str, tip_type: str = "general") -> list:
    """Get specific travel tips."""
    model = _get_model()
    prompt = f"""
Give 8 {tip_type} travel tips for {destination}.
Return as JSON array of strings. Each tip should be actionable and specific.
Return ONLY valid JSON array.
"""
    response = model.generate_content(prompt)
    text = response.text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return json.loads(text)
