"""
Simple web application for uploading a dataset (CSV/Excel/etc.),
cleaning it with the AgenticWorkflow, and showing visualizations.
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import traceback
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from agentic_workflow import AgenticWorkflow
import os
import uuid


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-secret-key-fallback")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Home page: upload a data file, run the workflow, and show results.
    """
    if request.method == "POST":
        file = request.files.get("data_file")

        if file is None or file.filename == "":
            flash("Please choose a data file to upload.")
            return redirect(request.url)

        allowed_exts = {".csv", ".xlsx", ".xls", ".json", ".parquet"}
        original_name = file.filename
        name, ext = os.path.splitext(original_name)
        if ext.lower() not in allowed_exts:
            flash("Unsupported file type. Please upload CSV, Excel, JSON, or Parquet.")
            return redirect(request.url)

        safe_name = secure_filename(original_name)
        unique_id = uuid.uuid4().hex[:8]
        saved_name = f"{os.path.splitext(safe_name)[0]}_{unique_id}{ext}"
        saved_path = os.path.join(UPLOAD_FOLDER, saved_name)
        file.save(saved_path)

        try:
            workflow = AgenticWorkflow(use_ai=True)
            output_name = os.path.splitext(saved_name)[0]
            results = workflow.run_workflow(
                input_file=saved_path,
                output_name=output_name,
                auto_clean=True,
                auto_visualize=True,
            )
        except Exception as e:
            traceback.print_exc()
            flash(f"Workflow failed: {str(e)}")
            return redirect(request.url)

        cleaned_file = None
        viz_files = []
        report_file = None

        for step in results.get("workflow_steps", []):
            if step.get("step") == "clean" and step.get("status") == "success":
                cleaned_file = step.get("cleaned_file")
            if step.get("step") == "visualize" and step.get("status") == "success":
                viz_files = step.get("viz_files", [])

        report_file = f"output/{output_name}_workflow_report.json"

        return render_template(
            "index.html",
            uploaded=True,
            original_filename=original_name,
            cleaned_file=cleaned_file,
            viz_files=viz_files,
            report_file=report_file,
        )

    # GET request
    return render_template("index.html", uploaded=False)


@app.route("/files/<path:filename>")
def serve_file(filename: str):
    """
    Serve generated files (cleaned CSV, visualizations, report) from the project root.
    """
    return send_from_directory(BASE_DIR, filename, as_attachment=False)


if __name__ == "__main__":
    # Run the web app using dynamic environment configuration
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)

