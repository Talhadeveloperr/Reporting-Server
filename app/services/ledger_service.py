# app/services/ledger_service.py
import io
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, LongTable, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from datetime import datetime

from app.reports.result_ledger_report import result_ledger_report


class PageNumCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for i, page in enumerate(self.pages):
            self.__dict__.update(page)
            self.draw_page_number(page_count)
            if i == page_count - 1: self.draw_last_page_footer()
            else: self.draw_regular_page_footer()
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        width, _ = landscape(A3)
        self.setFont("Helvetica", 8)
        self.drawCentredString((width/3)*2.5, 15, f"Page {self._pageNumber} of {page_count}")

    def draw_regular_page_footer(self):
        width, _ = landscape(A3)
        labels = ["Rechecker-I", "Rechecker-II", "Rechecker-III", "Prepared By", "Deputy Controller"]
        self._draw_footer_table(labels, 35, width)

    def draw_last_page_footer(self):
        width, _ = landscape(A3)
        labels1 = ["Rechecker-I", "Rechecker-II", "Rechecker-III", "Prepared By", "Deputy Controller"]
        labels2 = ["Additional Controller", "Controller Examination"]
        self._draw_footer_table(labels1, 80, width)
        self._draw_footer_table(labels2, 50, width)

    def _draw_footer_table(self, labels, y_pos, width):
        style = ParagraphStyle("FL", fontSize=6, alignment=1, fontName="Helvetica-Bold")
        col_w = (width - 40) / len(labels)
        t = LongTable([[Paragraph(l, style) for l in labels]], colWidths=[col_w]*len(labels))
        t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.5,colors.black),('ALIGN',(0,0),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        t.wrapOn(self, width, 100)
        t.drawOn(self, 20, y_pos)

class LedgerDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)

class LedgerService:
    @staticmethod
    def generate_ledger(batch, department, session):
  
        df = result_ledger_report.fetch_sql(batch, department, session)
        
        if df.empty: return None

        buffer = io.BytesIO()
        h_style = ParagraphStyle("H", fontSize=6, leading=7, alignment=1, fontName="Helvetica-Bold")
        c_style = ParagraphStyle("C", fontSize=6, leading=7, alignment=1)
        
        def P(text, style): return Paragraph(str(text) if text else "", style)

      
        codes = df["course_code"].unique()
        sorted_codes = [c for c in codes if 'Z' not in str(c)] + [c for c in codes if 'Z' in str(c)]
        
        master_cols = []
        exam_labels = {"G": "Sess.", "M": "Mid", "Q": "Final", "R": "Total", "S": "Grade"}
        subject_spans = [] 
        curr_idx = 3 

        for code in sorted_codes:
            sub = df[df["course_code"] == code]
            desc = sub.iloc[0]["course_desc"]
            cred = sub.iloc[0]["credit_hours"]
            count = 0
            
      
            e_types = ["G", "M", "Q", "R", "S"] if 'Z' not in str(code) else sub["examination_type"].unique()
            for ex in e_types:
                if ex in sub["examination_type"].values:
                    row_data = sub[sub["examination_type"] == ex].iloc[0]
                    disp_code = str(code)[str(code).rfind('Z')+1:] if 'Z' in str(code) else code
                    master_cols.append({
                        "orig": code, "code": disp_code, "ex": ex, "desc": desc, 
                        "cred": cred, "tot": row_data["total_marks"], 
                        "lbl": exam_labels.get(ex, ex)
                    })
                    count += 1
            if count > 0:
                subject_spans.append((curr_idx, curr_idx + count - 1))
                curr_idx += count

     
        table_data = []
        h1, h2, h3, h4, h5 = ([""] * (3 + len(master_cols)) for _ in range(5))
        h1[0], h1[1], h1[2] = P("Roll No", h_style), P("Reg No", h_style), P("Student Name", h_style)

        prev = None
        for i, col in enumerate(master_cols):
            idx = 3 + i
            if col['orig'] != prev:
                h1[idx], h2[idx], h3[idx] = P(col['code'], h_style), P(col['desc'], h_style), P(f"Cr:{col['cred']}", h_style)
            h4[idx], h5[idx] = P(col['lbl'], h_style), P(f"({col['tot']})", h_style)
            prev = col['orig']

        table_data.extend([h1, h2, h3, h4, h5])
        for roll, g in df.groupby("roll_no", sort=False):
            row = [P(roll, c_style), P(g.iloc[0]["registration_no"], c_style), P(g.iloc[0]["name"], c_style)]
            for col in master_cols:
                match = g[(g["course_code"] == col['orig']) & (g["examination_type"] == col['ex'])]
                row.append(P(match.iloc[0]["obtained_marks"] if not match.empty else "-", c_style))
            table_data.append(row)

      
        page_w, _ = landscape(A3)
        col_widths = [50, 60, 100] + [(page_w - 250)/len(master_cols)] * len(master_cols)
        main_table = LongTable(table_data, colWidths=col_widths, repeatRows=5)
        
        t_style = [('GRID',(0,0),(-1,-1),0.25,colors.grey),('BACKGROUND',(0,0),(-1,4),colors.whitesmoke),('SPAN',(0,0),(0,4)),('SPAN',(1,0),(1,4)),('SPAN',(2,0),(2,4))]
        for s, e in subject_spans:
            for r in range(3): t_style.append(('SPAN', (s, r), (e, r)))
        main_table.setStyle(TableStyle(t_style))

        doc = LedgerDocTemplate(buffer, pagesize=landscape(A3), leftMargin=20, rightMargin=20, topMargin=20, bottomMargin=110)
        
        def on_p(canv, doc):
            canv.saveState()
            canv.setFont("Helvetica", 8)
            canv.drawCentredString(landscape(A3)[0]/2, 15, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
            canv.restoreState()

        frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)
        doc.addPageTemplates([PageTemplate(id='L', frames=[frame], onPage=on_p)])
        
        story = [Paragraph("UNIVERSITY OF GUJRAT", ParagraphStyle("T", fontSize=16, alignment=1)), Spacer(1,15), main_table]
        doc.build(story, canvasmaker=PageNumCanvas)
        buffer.seek(0)
        return buffer