import pandas as pd
import gc
from app.reports.base_report import BaseReport
from app.database.connection import get_connection_student_ledger
from app.database.query_loader import load_sql
from app.config import Config_student_ledger  


class ResultLedgerReport(BaseReport):
    MAX_CACHE_SIZE = 3

    def __init__(self):
        super().__init__(name="ResultLedgerReport")
        self.df_cache = {}

    def fetch_sql(self, batch, dept, session):
        cache_key = f"{batch}_{dept}_{session}"

        
        if cache_key in self.df_cache:
            return self.df_cache[cache_key].copy()

        
        if len(self.df_cache) >= self.MAX_CACHE_SIZE:
            self.df_cache.pop(next(iter(self.df_cache)))
            gc.collect()

        conn = None
        cursor = None

        try:
            
            sql = load_sql("student_result.sql")  
            params = (batch, dept, session)

            print(" Ledger Params:", params)

         
            conn = get_connection_student_ledger()
            cursor = conn.cursor()

            
            cursor.execute("SET NOCOUNT ON;")
            cursor.execute(f"USE [{Config_student_ledger.DB_NAME}]")

            
            cursor.execute(sql, params)

          
            if cursor.description is None:
                print(" Stored procedure returned no result set")
                return pd.DataFrame()

            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

            if not rows:
                print(f" No data for batch={batch}, dept={dept}, session={session}")
                return pd.DataFrame()

            df = pd.DataFrame.from_records(rows, columns=columns)

        except Exception as e:
            print(" Ledger SQL Error:", e)
            return pd.DataFrame()

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

      
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

    
        self.df_cache[cache_key] = df
        return df.copy()

    def clear_cache(self, batch, dept, session):
        self.df_cache.pop(f"{batch}_{dept}_{session}", None)
        gc.collect()



result_ledger_report = ResultLedgerReport()
