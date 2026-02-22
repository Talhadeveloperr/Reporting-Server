# app/database/query_loader.py
import os

_sql_cache = {}
BASE_DIR = os.path.join(os.path.dirname(__file__), "queries")

def load_sql(filename: str) -> str:
    """
    Loads and caches SQL text from the /queries folder.
    """
    if filename in _sql_cache:
        return _sql_cache[filename]

    file_path = os.path.join(BASE_DIR, filename)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"SQL file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        sql = f.read().strip()

    _sql_cache[filename] = sql
    return sql
