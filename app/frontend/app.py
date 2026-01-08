"""
Flask frontend application for AI Agent web interface.

Serves the HTML UI and proxies requests to the FastAPI backend.
"""

import os
from flask import Flask, render_template, jsonify
from flask_cors import CORS

# Create Flask app
app = Flask(__name__)
CORS(app)

# Get FastAPI backend URL from environment
FASTAPI_URL = os.environ.get("FASTAPI_URL", "http://localhost:8000")


@app.route("/")
def index():
    """
    Render main page.
    
    Returns:
        Rendered HTML template
    """
    return render_template("index.html", fastapi_url=FASTAPI_URL)


@app.route("/health")
def health():
    """
    Health check endpoint.
    
    Returns:
        JSON health status
    """
    return jsonify({"status": "healthy", "service": "frontend"})


if __name__ == "__main__":
    # Run Flask app
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("FLASK_PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    
    app.run(host=host, port=port, debug=debug)
