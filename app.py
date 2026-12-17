"""Flask application serving the interactive Banking & Loan Risk Analysis Dashboard."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from flask import Flask, jsonify, render_template, request

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.dashboard_service import DashboardDataService

app = Flask(__name__)
data_service = DashboardDataService()


@app.route("/")
def index() -> str:
    """Render the interactive banking analytics dashboard."""
    filter_options = data_service.get_filter_options()
    return render_template("index.html", filter_options=filter_options)


@app.route("/api/filters", methods=["GET"])
def api_filters():
    """Return available filter values from the cleaned dataset."""
    return jsonify(data_service.get_filter_options())


@app.route("/api/dashboard-data", methods=["GET"])
def api_dashboard_data():
    """Return filtered KPIs, all 9 Chart.js datasets, and dynamic insights."""
    filters = {
        "loan_type": request.args.get("loan_type", "All"),
        "gender": request.args.get("gender", "All"),
        "education": request.args.get("education", "All"),
        "age_group": request.args.get("age_group", "All"),
        "occupation": request.args.get("occupation", "All"),
    }
    payload = data_service.get_dashboard_payload(filters)
    return jsonify(payload)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
