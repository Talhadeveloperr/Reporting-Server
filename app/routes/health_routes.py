# app/routes/health_routes.py - OPTIMALLY CORRECTED

import time
import shutil
from flask import Blueprint, jsonify
from app.database.connection import get_connection
from app.utils.logger import get_logger

logger = get_logger("health", "health.log")

try:
    import psutil
except ImportError:
    psutil = None
    logger.warning("psutil module not found. RAM checks will be disabled.")

health_bp = Blueprint("health", __name__)

@health_bp.route("/health", methods=["GET"])
def liveness_check():


    logger.info("Liveness Check Passed.")
    return jsonify({"status": "healthy", "service": "Flask Reporting Service"}), 200

@health_bp.route("/ready", methods=["GET"])
def readiness_check():

    start_time = time.time()
    health_status = {
        "status": "healthy",
        "service": "Flask Reporting Service",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "checks": {}
    }
    status_code = 200

 
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()

        
        health_status["checks"]["database"] = "ok"
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["checks"]["database"] = f"failed: {str(e)}"
        status_code = 503  
        logger.error(f"Readiness Check Failed - DB Connection: {e}")

    
    try:
        total, used, free = shutil.disk_usage("/")
        free_mb = free // (1024 * 1024)
        health_status["checks"]["disk_space_mb"] = free_mb
        
        if free_mb < 500: 

            health_status["status"] = "degraded"
            health_status["checks"]["disk_warning"] = "Low disk space"
            logger.warning(f"Low Disk Space: {free_mb}MB free")
    except Exception:
        health_status["checks"]["disk_space"] = "unknown"

   
    if psutil:
        try:
            mem = psutil.virtual_memory()
            health_status["checks"]["memory_percent"] = mem.percent
            if mem.percent > 90:
                health_status["status"] = "degraded"
                logger.warning(f"High Memory Usage: {mem.percent}%")
        except Exception:
            pass
    else:
        health_status["checks"]["memory"] = "psutil_not_installed"

   
    duration = time.time() - start_time
    health_status["response_time_ms"] = round(duration * 1000, 2)

    if status_code == 200:
        logger.info(f"Readiness Check Passed | Time: {health_status['response_time_ms']}ms | RAM: {health_status['checks'].get('memory_percent')}%")

    return jsonify(health_status), status_code