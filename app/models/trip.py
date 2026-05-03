"""
Data models for trips, itineraries, and sessions.
Uses plain Python dataclasses — no DB required for basic use.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import json


@dataclass
class TripRequest:
    destination: str
    days: int = 5
    travelers: int = 2
    budget: str = "mid-range"          # budget | mid-range | luxury
    interests: List[str] = field(default_factory=list)
    travel_style: str = "balanced"     # balanced | relaxed | packed | family | romantic | solo
    start_date: Optional[str] = None   # ISO date string

    def validate(self) -> List[str]:
        errors = []
        if not self.destination.strip():
            errors.append("Destination is required.")
        if not (1 <= self.days <= 30):
            errors.append("Days must be between 1 and 30.")
        if not (1 <= self.travelers <= 50):
            errors.append("Travelers must be between 1 and 50.")
        if self.budget not in ("budget", "mid-range", "luxury"):
            errors.append("Budget must be budget, mid-range, or luxury.")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DayActivity:
    time: str
    activities: List[str]
    place: str
    tips: str
    estimated_cost: str


@dataclass
class DayPlan:
    day: int
    theme: str
    morning: Dict[str, Any]
    afternoon: Dict[str, Any]
    evening: Dict[str, Any]
    meals: Dict[str, str]
    transport: str
    daily_budget: str


@dataclass
class Itinerary:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    destination: str = ""
    summary: str = ""
    days: List[Dict[str, Any]] = field(default_factory=list)
    total_budget_estimate: Dict[str, str] = field(default_factory=dict)
    packing_list: List[str] = field(default_factory=list)
    cultural_tips: List[str] = field(default_factory=list)
    must_try_foods: List[str] = field(default_factory=list)
    safety_tips: List[str] = field(default_factory=list)
    best_time_to_visit: str = ""
    local_language: str = ""
    currency: str = ""
    timezone: str = ""
    emergency_numbers: Dict[str, str] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    request: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: dict) -> "Itinerary":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Destination:
    name: str
    country: str = ""
    country_code: str = ""
    lat: float = 0.0
    lon: float = 0.0
    description: str = ""
    image_url: str = ""
    tags: List[str] = field(default_factory=list)
    rating: float = 0.0
    best_months: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class WeatherData:
    city: str
    temp: float
    feels_like: float
    humidity: int
    description: str
    icon_url: str
    wind_speed: float
    condition: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
