"""
Main routes - Home, Search, Destination pages
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from app.services import (
    geocode_destination, get_destination_images,
    get_destination_insights, get_current_weather,
    get_attractions, get_nearby_hotels, get_nearby_restaurants,
    get_popular_currencies
)

main_bp = Blueprint("main", __name__)

POPULAR_DESTINATIONS = [
    {"name": "Paris", "country": "France", "emoji": "🗼", "tag": "City of Light"},
    {"name": "Bali", "country": "Indonesia", "emoji": "🌴", "tag": "Island Paradise"},
    {"name": "Tokyo", "country": "Japan", "emoji": "⛩️", "tag": "Futuristic Culture"},
    {"name": "New York", "country": "USA", "emoji": "🗽", "tag": "The Big Apple"},
    {"name": "Rome", "country": "Italy", "emoji": "🏛️", "tag": "Eternal City"},
    {"name": "Dubai", "country": "UAE", "emoji": "🌆", "tag": "Desert Luxury"},
    {"name": "Bangkok", "country": "Thailand", "emoji": "🛕", "tag": "Street Food Heaven"},
    {"name": "Barcelona", "country": "Spain", "emoji": "🎨", "tag": "Art & Architecture"},
    {"name": "London", "country": "UK", "emoji": "🎡", "tag": "Royal Heritage"},
    {"name": "Sydney", "country": "Australia", "emoji": "🦘", "tag": "Harbour City"},
    {"name": "Istanbul", "country": "Turkey", "emoji": "🕌", "tag": "East Meets West"},
    {"name": "Santorini", "country": "Greece", "emoji": "🌅", "tag": "Cliffside Bliss"},
]


@main_bp.route("/")
def index():
    return render_template("pages/index.html",
                           popular_destinations=POPULAR_DESTINATIONS,
                           currencies=get_popular_currencies())


@main_bp.route("/destination/<destination>")
def destination(destination):
    return render_template("pages/destination.html", destination=destination)


@main_bp.route("/plan")
def plan():
    dest = request.args.get("destination", "")
    return render_template("pages/plan.html", destination=dest)


@main_bp.route("/itinerary")
def itinerary():
    return render_template("pages/itinerary.html")


@main_bp.route("/explore")
def explore():
    return render_template("pages/explore.html",
                           popular_destinations=POPULAR_DESTINATIONS)


@main_bp.route("/about")
def about():
    return render_template("pages/about.html")
