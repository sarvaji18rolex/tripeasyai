"""
TripPlanner App Factory
"""
from flask import Flask
from flask_cors import CORS
from flask_caching import Cache
from config import Config

cache = Cache()


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)

    # Extensions
    CORS(app)
    cache.init_app(app)

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.api import api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("pages/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import jsonify, request
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error", "success": False}), 500
        from flask import render_template
        return render_template("pages/404.html"), 500

    return app
