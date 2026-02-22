# app/services/csv_service.py

import os
import time
import pandas as pd
import tempfile
from app.utils.logger import get_logger

logger = get_logger("performance.log")

class CSVService:
    @staticmethod
    def generate_report_csv(data, filename="report.csv"):

        start_time = time.time() 

        try:
         
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
            file_path = tmp.name
            tmp.close() 

            if not data:
                logger.warning("No data provided for CSV generation")
              
                pd.DataFrame().to_csv(file_path, index=False)
                return file_path


            df = pd.DataFrame(data)

            df.to_csv(file_path, index=False, encoding='utf-8-sig') 
            elapsed = time.time() - start_time

            logger.info(f"CSV Generated (Disk) | Rows: {len(df)} | Time: {elapsed:.2f}s | Path: {file_path}")
            return file_path

        except Exception as e:
            logger.exception(f"Failed to generate CSV: {e}")
          
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            raise