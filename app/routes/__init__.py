# app/routes/__init__.py

from flask import Blueprint

# Main blueprint container for all routes
report_bp = Blueprint("reports", __name__)
health_bp = Blueprint("health", __name__)
async_bp = Blueprint("async", __name__)
