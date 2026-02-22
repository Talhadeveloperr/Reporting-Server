#app/reports/qec_report.py

import pandas as pd
import numpy as np  
import gc
import time
from app.reports.base_report import BaseReport
from app.database.connection import get_connection
from app.database.query_loader import load_sql

class QecReport(BaseReport):


    MAX_CACHE_SIZE = 5
    CACHE_TTL_SECONDS = 5 * 24 * 60 * 60  # 5 Days in seconds

    def __init__(self):
        super().__init__(name="QecReport")
        self.df_cache = {} 
        
       
        self.report_title = "QEC Survey Statistical Report"
        self.report_filename = "QEC_Stats_Report"
        self.MAX_SCORE = 5 # Defined for Likert scale processing

    def _is_expired(self, timestamp):
        """Check if the cached item is older than 5 days."""
        return (time.time() - timestamp) > self.CACHE_TTL_SECONDS

    def fetch_sql(self, semester_code="F25"):
        key = f"{semester_code}"

        if key in self.df_cache:
            entry = self.df_cache[key]
            if not self._is_expired(entry['timestamp']):
                return entry['df'].copy()
            else:
                del self.df_cache[key]
                gc.collect()

        if len(self.df_cache) >= self.MAX_CACHE_SIZE:
            oldest_key = next(iter(self.df_cache))
            del self.df_cache[oldest_key]
            gc.collect()

        sql = load_sql("qec_report.sql")
        conn = get_connection()
        params = (semester_code)
        df = pd.read_sql_query(sql, conn, params=params)
        conn.close()

        self.df_cache[key] = {
            'df': df,
            'timestamp': time.time()
        }
        
        return df.copy()

    def process_dataframe(self, df, Department_Desc=None, Course_Code=None,courseid=None, sectionid=None, sqid=None):

        start = pd.Timestamp.now()
        
        if df.empty:
            return df

      
        filters = {
            'Department_Desc': Department_Desc,
            'Course_Code': Course_Code,
            'courseid': courseid,
            'sectionid': sectionid,
            'sqid': sqid
        }
        
      
        for column, value in filters.items():
            if value is not None:
                df = df[df[column] == value]

        if df.empty:
            return pd.DataFrame()

        group_cols = [col for col, val in filters.items() if val is not None]
        if not group_cols:
            group_cols = ['Department_Desc']

        
        df = df.copy()
        df['value'] = pd.to_numeric(df['value'], errors='coerce')

       
        stats = df.groupby(group_cols)['value'].agg(
            Mean='mean',
            SD=lambda x: np.std(x, ddof=0),
            Count='count',
            Sum='sum'
        ).reset_index()

        
        stats['Percentage'] = (stats['Sum'] / (stats['Count'] * self.MAX_SCORE)) * 100
        stats['Mean'] = stats['Mean'].round(2)
        stats['SD'] = stats['SD'].round(2)
        stats['Percentage'] = stats['Percentage'].round(2).astype(str) + '%'

        
        final_cols = group_cols + ['Mean', 'SD', 'Percentage']
        result = stats[final_cols]

        self._last_df_time = (pd.Timestamp.now() - start).total_seconds()
        return result

    def render_html(self, df):
        from flask import render_template
        return render_template("report_table.html", rows=df.to_dict(orient="records"))

    def get_paginated(self, start, length, semester_code, dept_code):
        def workflow():
            df_sql = self.fetch_sql(semester_code, dept_code)
            df_processed = self.process_dataframe(df_sql)
            
        
            df_page = df_processed.iloc[start:start + length]
            self._last_total_rows = len(df_processed)
            return df_page.to_dict(orient="records")

        self.execute(lambda: pd.DataFrame(workflow()))
        return getattr(self, "_last_total_rows", 0), workflow()

    def clear_cache(self, semester_code, dept_code):
        key = f"{semester_code}_{dept_code}"
        if key in self.df_cache:
            del self.df_cache[key]
            gc.collect()


qec_report = QecReport()