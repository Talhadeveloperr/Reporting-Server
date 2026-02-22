# app/utils/logger.py
import logging
import os
import sys


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
formatter = logging.Formatter(LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")


def create_logger(name: str, filename: str, level=logging.INFO, stream: bool = False) -> logging.Logger:

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

  
    file_path = os.path.join(LOG_DIR, filename)
    file_handler = logging.FileHandler(file_path, mode='a', encoding='utf-8')  
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    
    if stream:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    return logger


app_logger = create_logger("app", "app.log", stream=True)
request_logger = create_logger("request", "request.log")
performance_logger = create_logger("performance", "performance.log")


def get_logger(name: str = None, filename: str = None) -> logging.Logger:
    if not name:
        return app_logger

    base = os.path.splitext(name)[0].lower()
    if base in ("app", "reporting_service", "application"):
        return app_logger
    if base in ("request", "request_logger"):
        return request_logger
    if base in ("performance", "performance_logger"):
        return performance_logger

    fname = filename if filename else f"{base}.log"
    return create_logger(base, fname)

def log_info(msg: str):
    app_logger.info(msg)

def log_error(msg: str):
    app_logger.error(msg)

def log_request(msg: str):
    request_logger.info(msg)

def log_performance(report: str, sql_time: float, df_time: float, html_time: float, total_time: float, rows: int = None, paginated: bool = False):
    mode = " (Paginated)" if paginated else ""
    row_info = f" | Rows: {rows}" if rows is not None else ""
    
    message = (
        f"Report: {report}{mode} | "
        f"SQL: {sql_time:.4f}s | "
        f"Pandas: {df_time:.4f}s | "
        f"HTML: {html_time:.4f}s | "
        f"TOTAL: {total_time:.4f}s{row_info}"
    )
    performance_logger.info(message)
