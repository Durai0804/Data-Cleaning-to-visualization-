"""
Simple web application for uploading a dataset (CSV/Excel/etc.),
cleaning it with the AgenticWorkflow, and showing visualizations.

Production-ready for deployment on Render.
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import traceback
import secrets
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash, jsonify
from werkzeug.utils import secure_filename
from agentic_workflow import AgenticWorkflow
import os
import uuid
import logging

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
app = Flask(__name__)

# --- Security: secret key ---------------------------------------------------
# In production, set the FLASK_SECRET_KEY env var via Render dashboard.
# The render.yaml blueprint auto-generates one for you.
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

# --- File upload config ------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Max upload size: 16 MB (protects against OOM on free-tier instances)
MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_MB", 16)) * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json", ".parquet"}

# --- Logging -----------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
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

        original_name = file.filename
        name, ext = os.path.splitext(original_name)
        if ext.lower() not in ALLOWED_EXTENSIONS:
            flash("Unsupported file type. Please upload CSV, Excel, JSON, or Parquet.")
            return redirect(request.url)

        safe_name = secure_filename(original_name)
        unique_id = uuid.uuid4().hex[:8]
        saved_name = f"{os.path.splitext(safe_name)[0]}_{unique_id}{ext}"
        saved_path = os.path.join(UPLOAD_FOLDER, saved_name)
        file.save(saved_path)

        logger.info("File uploaded: %s → %s", original_name, saved_path)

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
            logger.error("Workflow failed for %s: %s", original_name, str(e))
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

        logger.info(
            "Workflow complete for %s — cleaned=%s, viz=%d",
            original_name,
            cleaned_file,
            len(viz_files),
        )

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


# ---------------------------------------------------------------------------
# Error handlers (production-friendly)
# ---------------------------------------------------------------------------
@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file-too-large errors."""
    max_mb = MAX_CONTENT_LENGTH // (1024 * 1024)
    flash(f"File too large. Maximum upload size is {max_mb} MB.")
    return redirect(url_for("index"))


@app.errorhandler(500)
def internal_server_error(error):
    """Handle unexpected server errors."""
    logger.error("Internal Server Error: %s", error)
    flash("Something went wrong on the server. Please try again with a smaller file.")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Health-check endpoint (useful for Render's health checks)
# ---------------------------------------------------------------------------
@app.route("/healthz")
def health_check():
    """Simple health-check endpoint for Render."""
    return jsonify({"status": "ok"}), 200


# ---------------------------------------------------------------------------
# Local dev server
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Run the web app using dynamic environment configuration
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
