# app/services/pdf_service.py
import os
import time
import tempfile
from datetime import datetime
from typing import List, Dict, Any, Tuple

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.units import mm

from app.utils.logger import get_logger

logger = get_logger("performance.log")


class PDFService:


    # Layout & style constants
    PAGE_SIZE = landscape(A4)
    PAGE_WIDTH, PAGE_HEIGHT = PAGE_SIZE

    MARGIN_LEFT = 20
    MARGIN_RIGHT = 20
    
 
    MARGIN_TOP_FIRST = 110 
    MARGIN_TOP_LATER = 50    
    
    MARGIN_BOTTOM = 40

    USEABLE_WIDTH = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT

    FONT_HEADER = "Helvetica-Bold"
    FONT_DATA = "Helvetica"
    FONT_SIZE_HEADER = 9
    FONT_SIZE_DATA = 8

 
    MIN_HEADER_HEIGHT = 20
    
    ROW_PADDING = 4          
    LINE_LEADING = 9        
    HEADER_LEADING = 10     

    HEADER_BG = colors.HexColor("#003366")
    HEADER_TEXT_COLOR = colors.whitesmoke
    GRID_COLOR = colors.grey
    STRIPE_COLOR = colors.whitesmoke

    current_dir = os.path.dirname(os.path.abspath(__file__))
    LOGO_RELATIVE_PATH = os.path.join(current_dir, 'logo.png')

    @staticmethod
    def _wrap_text(text: str, font_name: str, font_size: int, max_width: float) -> List[str]:

        if text is None:
            return [""]

        text = str(text)
        if text == "":
            return [""]


        paragraphs = text.splitlines()
        wrapped_lines: List[str] = []

        for para in paragraphs:
            words = para.split()
            if not words:
                wrapped_lines.append("")
                continue

            current_line = words[0]
            for word in words[1:]:
      
                trial = current_line + " " + word
                trial_width = stringWidth(trial, font_name, font_size)
                if trial_width <= max_width:
                    current_line = trial
                else:
                    wrapped_lines.append(current_line)
                    current_line = word
            wrapped_lines.append(current_line)


        final_lines: List[str] = []
        for line in wrapped_lines:
            if stringWidth(line, font_name, font_size) <= max_width:
                final_lines.append(line)
                continue


            token = ""
            for ch in line:
                token_trial = token + ch
                if stringWidth(token_trial, font_name, font_size) <= max_width:
                    token = token_trial
                else:
                    if token:
                        final_lines.append(token)
                    token = ch
            if token:
                final_lines.append(token)

        return final_lines

    @staticmethod
    def _calculate_col_widths(columns: List[str], available_width: float) -> List[float]:
        col_weights = {}
        for col in columns:
            c_low = col.lower()
 
            if any(x in c_low for x in ["desc", "name", "title", "address", "program", "faculty", "remarks", "email","Fee_Challan_No"]):
                col_weights[col] = 3.0
      
            elif any(x in c_low for x in ["date", "time", "status", "phone", "cnic", "Fee_Challan_No", "Roll_No", "reg"]):
                col_weights[col] = 2.0
        
            else:
                col_weights[col] = 1.0

        total = sum(col_weights.values())
        return [(col_weights[col] / total) * available_width for col in columns]

    @staticmethod
    def _draw_header_footer(c: canvas.Canvas, doc_title: str, is_first_page: bool, page_width: float, page_height: float):

        
        c.setFont(PDFService.FONT_DATA, 8)
        c.setFillColor(colors.black)
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.drawString(PDFService.MARGIN_LEFT, 20, f"Printed on: {date_str}")
        c.drawRightString(page_width - PDFService.MARGIN_RIGHT, 20, f"Page {c.getPageNumber()}")

     
        if is_first_page:
            try:
                current_dir = os.path.dirname(os.path.abspath(__file__))
                logo_path = os.path.abspath(os.path.join(current_dir, PDFService.LOGO_RELATIVE_PATH))
                if os.path.exists(logo_path):
                 
                    c.drawImage(logo_path, PDFService.MARGIN_LEFT, page_height - 95, width=60, height=60, mask="auto", preserveAspectRatio=True)
            except Exception as ex:
                logger.warning("Error drawing logo: %s", ex)

      
            c.setFont(PDFService.FONT_HEADER, 18)
            c.setFillColor(colors.black)
            c.drawCentredString(page_width / 2.0, page_height - 50, "UNIVERSITY OF GUJRAT")

            c.setFont(PDFService.FONT_DATA, 14)
            c.setFillColor(colors.HexColor("#444444"))
            c.drawCentredString(page_width / 2.0, page_height - 75, doc_title)

    
            c.setStrokeColor(PDFService.HEADER_BG)
            c.setLineWidth(1)
            c.line(PDFService.MARGIN_LEFT, page_height - 100, page_width - PDFService.MARGIN_RIGHT, page_height - 100)

    @staticmethod
    def generate_report_pdf(data: List[Dict[str, Any]], report_title: str ) -> str:

        start_time = time.time()

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        file_path = tmp.name
        tmp.close()

        try:
            c = canvas.Canvas(file_path, pagesize=PDFService.PAGE_SIZE)
            c.setTitle(report_title)

            if not data:
                c.setFont(PDFService.FONT_DATA, 10)
                c.drawString(PDFService.MARGIN_LEFT, PDFService.PAGE_HEIGHT - 100, "No data available for this report.")
                c.save()
                return file_path


            columns = list(data[0].keys())


            col_widths = PDFService._calculate_col_widths(columns, PDFService.USEABLE_WIDTH)


            x_positions: List[float] = []
            cur_x = PDFService.MARGIN_LEFT
            for w in col_widths:
                x_positions.append(cur_x)
                cur_x += w

         
            header_wrapped_lines = []
            max_header_lines = 1

            for i, col in enumerate(columns):
                header_text = col.replace("_", " ").title()
                avail_w = col_widths[i] - 6 
                
                lines = PDFService._wrap_text(header_text, PDFService.FONT_HEADER, PDFService.FONT_SIZE_HEADER, avail_w)
                header_wrapped_lines.append(lines)
                max_header_lines = max(max_header_lines, len(lines))

            dynamic_header_height = (max_header_lines * PDFService.HEADER_LEADING) + (2 * PDFService.ROW_PADDING)
            dynamic_header_height = max(dynamic_header_height, PDFService.MIN_HEADER_HEIGHT)

            # Draw first page header & table header bar
            def draw_page_template(is_first_page: bool) -> float:

                PDFService._draw_header_footer(c, report_title, is_first_page, PDFService.PAGE_WIDTH, PDFService.PAGE_HEIGHT)

      
                if is_first_page:
                
                    header_top_y = PDFService.PAGE_HEIGHT - PDFService.MARGIN_TOP_FIRST
                else:
                  
                    header_top_y = PDFService.PAGE_HEIGHT - PDFService.MARGIN_TOP_LATER
       
                c.setFillColor(PDFService.HEADER_BG)
                
     
                rect_bottom_y = header_top_y - dynamic_header_height
                
                c.rect(PDFService.MARGIN_LEFT, rect_bottom_y, PDFService.USEABLE_WIDTH, dynamic_header_height, fill=1, stroke=0)

       
                c.setFillColor(PDFService.HEADER_TEXT_COLOR)
                c.setFont(PDFService.FONT_HEADER, PDFService.FONT_SIZE_HEADER)
                
                for i, lines in enumerate(header_wrapped_lines):
                    col_x = x_positions[i]
                    col_w = col_widths[i]
                    center_x = col_x + (col_w / 2.0)
                    
                    block_height = len(lines) * PDFService.HEADER_LEADING
                    
                    mid_y = rect_bottom_y + (dynamic_header_height / 2.0)
                    start_text_y = mid_y + (block_height / 2.0) - PDFService.FONT_SIZE_HEADER + 2

                    for line in lines:
                        c.drawCentredString(center_x, start_text_y, line)
                        start_text_y -= PDFService.HEADER_LEADING

  
                c.setStrokeColor(PDFService.GRID_COLOR)
                c.setLineWidth(0.5)
                c.line(PDFService.MARGIN_LEFT, rect_bottom_y, PDFService.PAGE_WIDTH - PDFService.MARGIN_RIGHT, rect_bottom_y)

        
                start_y = rect_bottom_y - 2
                return start_y

            y = draw_page_template(is_first_page=True)

         
            c.setFont(PDFService.FONT_DATA, PDFService.FONT_SIZE_DATA)
            c.setFillColor(colors.black)

            row_index = 0

            for row in data:
              
                cell_lines: List[List[str]] = []
                max_lines = 1
                for i, col in enumerate(columns):
                    cell_value = row.get(col, "")
                    avail_w = col_widths[i] - (2 * PDFService.ROW_PADDING)
                    if avail_w <= 0:
                        avail_w = max(10, col_widths[i] * 0.9)

                    lines = PDFService._wrap_text(cell_value, PDFService.FONT_DATA, PDFService.FONT_SIZE_DATA, avail_w)
                    cell_lines.append(lines)
                    if len(lines) > max_lines:
                        max_lines = len(lines)

        
                row_height = (max_lines * PDFService.LINE_LEADING) + (2 * PDFService.ROW_PADDING)

       
                if y - row_height < PDFService.MARGIN_BOTTOM:
                    c.showPage()
                    y = draw_page_template(is_first_page=False)
                    c.setFont(PDFService.FONT_DATA, PDFService.FONT_SIZE_DATA)
                    c.setFillColor(colors.black)

    
                if row_index % 2 == 1:
                    c.setFillColor(PDFService.STRIPE_COLOR)
                    c.rect(PDFService.MARGIN_LEFT, y - row_height, PDFService.USEABLE_WIDTH, row_height, fill=1, stroke=0)
                    c.setFillColor(colors.black)


                for i, lines in enumerate(cell_lines):
                    cell_x = x_positions[i] + PDFService.ROW_PADDING
                    text_y = y - PDFService.ROW_PADDING - PDFService.FONT_SIZE_DATA + 2
                    for line in lines:
                        c.drawString(cell_x, text_y, line)
                        text_y -= PDFService.LINE_LEADING

            
                c.setStrokeColor(PDFService.GRID_COLOR)
                c.setLineWidth(0.5)
                c.line(PDFService.MARGIN_LEFT, y - row_height, PDFService.PAGE_WIDTH - PDFService.MARGIN_RIGHT, y - row_height)

         
                for x_pos in x_positions:
                    c.line(x_pos, y, x_pos, y - row_height)
                c.line(PDFService.PAGE_WIDTH - PDFService.MARGIN_RIGHT, y, PDFService.PAGE_WIDTH - PDFService.MARGIN_RIGHT, y - row_height)

                y -= row_height
                row_index += 1

            c.save()
            elapsed = time.time() - start_time
            logger.info("PDF Generated  | Rows: %d | Time: %.2fs | Path: %s", row_index, elapsed, file_path)
            return file_path

        except Exception as exc:
            logger.exception("PDF generation failed: %s", exc)
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception:
                pass
            raise