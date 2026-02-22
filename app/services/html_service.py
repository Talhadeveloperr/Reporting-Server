# app/services/html_service.py

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os
import time
from app.utils.logger import log_performance


TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"])
)

class HTMLService:


    def __init__(self, template_name: str = "report_table.html"):
        self.template_name = template_name
        self.template = env.get_template(template_name)

    def render(self, df: pd.DataFrame, title: str = "Report") -> str:

        start_time = time.time()

        if df is None or df.empty:
            html_output = "<p>No data available.</p>"
        else:
         
            df_filled = df.fillna("")
           
            records = df_filled.to_dict(orient="records")
            columns = df_filled.columns.tolist()

            html_output = self.template.render(
                title=title,
                columns=columns,
                records=records
            )

        html_time = time.time() - start_time

 
        log_performance(
            report=title,
            sql_time=0,       
            df_time=0,        
            html_time=html_time,
            total_time=html_time,
            rows=len(df) if df is not None else 0
        )

        return html_output

