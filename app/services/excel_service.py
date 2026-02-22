# app/services/excel_service.py

import os
import time
import pandas as pd
import tempfile
from app.utils.logger import get_logger

logger = get_logger("performance.log")

class ExcelService:
    @staticmethod
    def generate_report_excel(data, filename="report.xlsx"):

        start_time = time.time() 

        try:
            
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
            file_path = tmp.name
            tmp.close()  

            if not data:
                logger.warning("No data provided for Excel generation")
                
                pd.DataFrame().to_excel(file_path, index=False)
                return file_path

           
            df = pd.DataFrame(data)

           
            df.to_excel(file_path, index=False, engine="openpyxl")

            
            elapsed = time.time() - start_time

            logger.info(f"Excel Generated (Disk) | Rows: {len(df)} | Time: {elapsed:.2f}s | Path: {file_path}")
            return file_path

        except Exception as e:
            logger.exception(f"Failed to generate Excel: {e}")
           
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            raise