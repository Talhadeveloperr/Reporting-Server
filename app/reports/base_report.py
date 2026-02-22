# reports/base_report.py

import time
from app.utils.logger import log_performance

class BaseReport:


    def __init__(self, name: str):
        self.report_name = name

    def execute(self, sql_function, *args, **kwargs):

        sql_time = 0.0
        df_time = 0.0
        html_time = 0.0
        total_time = 0.0
        rows = 0

        try:
            start_total = time.time()

            start_sql = time.time()
            df = sql_function(*args, **kwargs)
            sql_time = time.time() - start_sql


            rows = len(df) if hasattr(df, "__len__") else None

            start_df = time.time()
            df = self.process_dataframe(df)

            df_time = getattr(self, "_last_df_time", time.time() - start_df)

            start_html = time.time()
            html = self.render_html(df)
            html_time = time.time() - start_html

            total_time = time.time() - start_total

            log_performance(
                self.report_name,
                sql_time,
                df_time,
                html_time,
                total_time,
                rows=rows,
                paginated=False  
            )

            return html

        except Exception as e:
            raise e

    def process_dataframe(self, df):

        return df

    def render_html(self, df):

        return f"<p>{self.report_name} rendered {len(df) if df is not None else 0} rows.</p>"
