# run.py
import os
from app import create_app
from app.utils.logger import log_info, log_error

app = create_app()

if __name__ == "__main__":
    host = "0.0.0.0"  
    port = 3000
    debug = False  

    try:
        log_info(f"Starting Flask service on {host}:{port}")
        app.run(debug=debug, host=host, port=port)
    except Exception as e:
        log_error(f"Failed to start Flask app: {str(e)}")
