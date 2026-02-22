# app/routes/report_routes.py
import time
from flask import Blueprint, render_template, request, jsonify,send_file as flask_send_file
from app.reports.fee_challan_report import fee_challan_report
from app.utils.logger import log_request, log_error,log_performance
from app.services.pdf_service import PDFService
from app.services.excel_service import ExcelService
from app.services.csv_service import CSVService
from app.reports.result_ledger_report import result_ledger_report
from app.services.ledger_service import LedgerService
import os 
from app.reports.qec_report import qec_report
report_bp = Blueprint("report", __name__, url_prefix="/report")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
temp_dir = os.path.join(BASE_DIR, "static", "temp")
os.makedirs(temp_dir, exist_ok=True)

@report_bp.route("/fee_challan", methods=["GET"])
def fee_challan_page():
    try:
        log_request("Fee Challan report page opened")
        return render_template(
            "report_base.html",
            report_name="Fee Challan Report",
            report_id="fee-challan-table",
            report_html=""
        )
    except Exception as e:
        log_error(f"Error loading Fee Challan page: {str(e)}")
        return "<p>Error loading report page.</p>", 500



@report_bp.route("/api/fee_challan", methods=["GET"])
def fee_challan_api():
    try:
        start = int(request.args.get("start", 0))
        length = int(request.args.get("length", 50))
        draw = int(request.args.get("draw", 1))

        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not from_date or not to_date:
            return jsonify({
                "draw": draw,
                "recordsTotal": 0,
                "recordsFiltered": 0,
                "data": [],
                "error": "Please select From Date and To Date"
            })

      
        total, rows = fee_challan_report.get_paginated(start, length, from_date, to_date)

        return jsonify({
            "draw": draw,
            "recordsTotal": total,
            "recordsFiltered": total,
            "data": rows
        })

    except Exception as e:
        log_error(f"Fee Challan API Error: {str(e)}")
        return jsonify({"error": str(e)}), 500


from flask import send_file, jsonify
import os

@report_bp.route("/api/fee_challan/pdf", methods=["GET"])
def fee_challan_pdf():
    try:
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not from_date or not to_date:
            return jsonify({"error": "Please select From Date and To Date"}), 400

       
        rows = fee_challan_report.get_all(from_date, to_date)

        
        title = fee_challan_report.report_title 
        filename = f"{fee_challan_report.report_filename}_{from_date}_{to_date}.pdf"

      
        pdf_path = PDFService.generate_report_pdf(rows, report_title=title)

        
        response = flask_send_file(
            pdf_path,
            as_attachment=True,
            download_name=filename,
            mimetype="application/pdf"
        )

     
        @response.call_on_close
        def cleanup():
            try:
               
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
                
               
                fee_challan_report.clear_cache(from_date, to_date)
                
            except Exception as e:
                log_error(f"Cleanup failed: {str(e)}")

        return response

    except Exception as e:
        log_error(f"PDF export error: {str(e)}")
       
        fee_challan_report.clear_cache(from_date, to_date)
        return jsonify({"error": str(e)}), 500

    
@report_bp.route("/api/fee_challan/excel", methods=["GET"])
def fee_challan_excel():
    try:
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not from_date or not to_date:
            return jsonify({"error": "Please select From Date and To Date"}), 400


        rows = fee_challan_report.get_all(from_date, to_date)

        
        filename = f"{fee_challan_report.report_filename}_{from_date}_{to_date}.xlsx"

       
        excel_path = ExcelService.generate_report_excel(rows)

        
        response = flask_send_file(
            excel_path,
            as_attachment=True,
            download_name=filename,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

       
        @response.call_on_close
        def cleanup():
            try:
               
                if os.path.exists(excel_path):
                    os.remove(excel_path)
                
              
                fee_challan_report.clear_cache(from_date, to_date)
                
            except Exception as e:
                log_error(f"Cleanup failed: {str(e)}")

        return response

    except Exception as e:
        log_error(f"Excel generation error: {str(e)}")
       
        fee_challan_report.clear_cache(from_date, to_date)
        return jsonify({"error": str(e)}), 500


@report_bp.route("/api/fee_challan/csv", methods=["GET"])
def fee_challan_csv():
    try:
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not from_date or not to_date:
            return jsonify({"error": "Please select From Date and To Date"}), 400

       
        rows = fee_challan_report.get_all(from_date, to_date)

        
        filename = f"{fee_challan_report.report_filename}_{from_date}_{to_date}.csv"

       
        csv_path = CSVService.generate_report_csv(rows)

        
        response = flask_send_file(
            csv_path,
            as_attachment=True,
            download_name=filename,
            mimetype="text/csv"
        )

      
        @response.call_on_close
        def cleanup():
            try:
               
                if os.path.exists(csv_path):
                    os.remove(csv_path)

                fee_challan_report.clear_cache(from_date, to_date)
                
            except Exception as e:
                log_error(f"Cleanup failed: {str(e)}")

        return response

    except Exception as e:
        log_error(f"CSV export error: {str(e)}")
     
        fee_challan_report.clear_cache(from_date, to_date)
        return jsonify({"error": str(e)}), 500
    

@report_bp.route("/api/student_ledger/pdf", methods=["GET"])
def student_ledger_pdf():
    start_time = time.time()
    batch = request.args.get('batch') 
    dept = request.args.get('dept')
    session = request.args.get('session')

    if not all([batch, dept, session]):
        return jsonify({"error": "Missing parameters"}), 400

    try:
        
        pdf_buffer = LedgerService.generate_ledger(batch, dept, session)
       
        if pdf_buffer is None:
            return jsonify({"error": "No data found"}), 404

        
        total_time = time.time() - start_time
        log_performance(
            report=f"Ledger_{batch}",
            sql_time=total_time * 0.4,
            df_time=total_time * 0.2,
            html_time=total_time * 0.4,
            total_time=total_time
        )

        
        result_ledger_report.clear_cache(batch, dept, session)

        return flask_send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"Ledger_{batch}_{session}.pdf"
        )
        
    except Exception as e:
        log_error(f"Ledger Error: {str(e)}")
        return jsonify({"error": "Server Error", "details": str(e)}), 500
    
@report_bp.route("/api/qec_survey/pdf", methods=["GET"])
def qec_survey_pdf():
    try:
        
        semester_code = request.args.get("semester_code", "F25")
        
      
        dept_desc = request.args.get("Department_Desc")
        course_code = request.args.get("Course_Code")
        section_id = request.args.get("sectionid")
        sqid = request.args.get("sqid")


        df_sql = qec_report.fetch_sql(semester_code)
        

        df_processed = qec_report.process_dataframe(
            df_sql, 
            Department_Desc=dept_desc,
            Course_Code=course_code,
            sectionid=section_id,
            sqid=sqid
        )

        if df_processed.empty:
            return jsonify({"error": "No data found for the selected criteria"}), 404


        rows = df_processed.to_dict(orient="records")


        title = qec_report.report_title
        filename = f"{qec_report.report_filename}_{semester_code}.pdf"

        pdf_path = PDFService.generate_report_pdf(rows, report_title=title)


        response = flask_send_file(
            pdf_path,
            as_attachment=True,
            download_name=filename,
            mimetype="application/pdf"
        )

        @response.call_on_close
        def cleanup():
            try:
             
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
                
                
                qec_report.clear_cache(semester_code)
                
            except Exception as e:
                from app.utils.logger import log_error
                log_error(f"QEC PDF Cleanup failed: {str(e)}")

        return response

    except Exception as e:
        from app.utils.logger import log_error
        from flask import jsonify
        log_error(f"QEC PDF export error: {str(e)}")
        
    
        qec_report.clear_cache(semester_code)
        return jsonify({"error": str(e)}), 500    