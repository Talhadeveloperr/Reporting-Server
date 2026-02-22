# app/__init__.py
import os
from flask import Flask
from flask_cors import CORS
from app.routes.report_routes import report_bp
from app.routes.health_routes import health_bp
from app.routes.async_routes import async_bp
from app.utils.logger import log_info, log_error

def create_app():
    # Use absolute paths inside Docker
    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_folder = os.path.join(base_dir, "templates")
    static_folder = os.path.join(base_dir, "static")

    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)

    # -----------------------------
    # Enable CORS globally for API routes
    # -----------------------------
    CORS(app, resources={r"/report/api/*": {"origins": "*"}})  # Allow all origins for API routes

    # -----------------------------
    # Register blueprints
    # -----------------------------
    app.register_blueprint(report_bp)
    
    # FIX: Remove url_prefix here because the route file already defines "/health"
    app.register_blueprint(health_bp) 
    
    app.register_blueprint(async_bp, url_prefix="/async")

    # -----------------------------
    # Global error handlers
    # -----------------------------
    @app.errorhandler(404)
    def not_found(error):
        log_error(f"404 Error: {error}")
        return "<h1>404 - Page Not Found</h1>", 404

    @app.errorhandler(500)
    def server_error(error):
        log_error(f"500 Error: {error}")
        return "<h1>500 - Internal Server Error</h1>", 500

    log_info("Flask app initialized with templates, static folder, and CORS enabled")
    return app