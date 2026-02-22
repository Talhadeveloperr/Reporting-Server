# app/routes/async_routes.py

from flask import Blueprint, request, jsonify
from threading import Thread
from app.utils.logger import log_request, log_info, log_error

async_bp = Blueprint("async", __name__)

def async_task(func, *args, **kwargs):

    try:
        thread = Thread(target=func, args=args, kwargs=kwargs)
        thread.start()
        log_info(f"Async task started: {func.__name__}")
        return True
    except Exception as e:
        log_error(f"Failed to start async task: {str(e)}")
        return False

@async_bp.route("/async/run_task", methods=["POST"])
def run_async():

    log_request("Async task request received")
    data = request.get_json()
    task_name = data.get("task_name")



    return jsonify({"status": "success", "task": task_name, "message": "Task started in background"})
