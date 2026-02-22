# app/reports/fee_challan_report.py

import pandas as pd
import gc
from app.reports.base_report import BaseReport
from app.database.connection import get_connection
from app.database.query_loader import load_sql

class FeeChallanReport(BaseReport):

    MAX_CACHE_SIZE = 5

    def __init__(self):
        super().__init__(name="FeeChallanReport")

        self.df_cache = {} 
        
        self.bank_code = "BOP6510031945600432"
        self.branch_code = "BSRASH"
        self.extra_param = ""


        self.report_title = "Fee Challan Status Report"
        self.report_filename = "Fee_Challan_Report"


        self.columns_to_exclude = [
            "Semester_Code", "Campus_Desc", "FromDate", "ToDate", "bb_name"
        ]

        self.columns_to_rename = {
            "Department_Desc": "Department",
            "Program_Desc": "Program",
            "Faculty_Desc": "Faculty",
            "Session_Desc": "Session",
            "Fee_Challan_No": "Challan No"
        }


    def fetch_sql(self, from_date="2024-01-01", to_date="2024-12-31"):
        key = f"{from_date}_{to_date}_{self.bank_code}_{self.branch_code}"

        if key in self.df_cache:
            return self.df_cache[key].copy()


        if len(self.df_cache) >= self.MAX_CACHE_SIZE:

            oldest_key = next(iter(self.df_cache))
            del self.df_cache[oldest_key]
            gc.collect()


        sql = load_sql("fee_challan.sql")
        conn = get_connection()
        params = (from_date, to_date, self.bank_code, self.branch_code, self.extra_param)
        df = pd.read_sql_query(sql, conn, params=params)
        conn.close()


        self.df_cache[key] = df
        
    
        return df.copy()

   
    def process_dataframe(self, df):
        start = pd.Timestamp.now()
        df = df.fillna("") 
        
       
        if self.columns_to_exclude:
            existing_cols = [c for c in self.columns_to_exclude if c in df.columns]
            if existing_cols:
                df = df.drop(columns=existing_cols)
        
        
        if self.columns_to_rename:
            df = df.rename(columns=self.columns_to_rename)

        self._last_df_time = (pd.Timestamp.now() - start).total_seconds()
        return df

  
    def render_html(self, df):
        from flask import render_template
        return render_template("report_table.html", rows=df.to_dict(orient="records"))

   
    def get_paginated(self, start, length, from_date, to_date):
        def workflow():
            df_sql = self.fetch_sql(from_date, to_date)
            df_processed = self.process_dataframe(df_sql)
            
            df_page = df_processed.iloc[start:start + length]
            self._last_total_rows = len(df_processed)
            return df_page.to_dict(orient="records")

        self.execute(lambda: pd.DataFrame(workflow()))
        return getattr(self, "_last_total_rows", 0), workflow()


    def get_all(self, from_date, to_date):
        def workflow():
            df_sql = self.fetch_sql(from_date, to_date)
            df_processed = self.process_dataframe(df_sql)
            self._last_total_rows = len(df_processed)
            return df_processed.to_dict(orient="records")

        self.execute(lambda: pd.DataFrame(workflow()))
        return workflow()

   
    def clear_cache(self, from_date, to_date):

        key = f"{from_date}_{to_date}_{self.bank_code}_{self.branch_code}"
        if key in self.df_cache:
            del self.df_cache[key]
            gc.collect()


fee_challan_report = FeeChallanReport()