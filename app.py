import os
from flask import Flask, jsonify
from flask_cors import CORS
import config
from db_service.database import verify_connection, close_driver

# Initialize the Flask application
app = Flask(__name__)

# Enable Cross-Origin Resource Sharing (CORS)
CORS(app)

# Register blueprints for the RESTful endpoints
from api_get_service.routes import get_bp
from api_post_service.routes import post_bp
from api_put_service.routes import put_bp
from api_delete_service.routes import delete_bp

app.register_blueprint(get_bp)
app.register_blueprint(post_bp)
app.register_blueprint(put_bp)
app.register_blueprint(delete_bp)

# Automatically close Neo4j driver connection when application context drops
app.teardown_appcontext(close_driver)

@app.route("/")
def index():
    return jsonify({
        "service": "University Student RESTful API - Active",
        "database": "Neo4j Graph Database",
        "documentation": "Check README.md for endpoint specifications"
    }), 200

@app.route("/health-check")
def health_check():
    db_ok = verify_connection()
    return jsonify({
        "status": "healthy" if db_ok else "unhealthy",
        "database_connected": db_ok
    }), 200 if db_ok else 500

if __name__ == "__main__":
    print("Verifying database connectivity to Neo4j...")
    if verify_connection():
        print("Connected to Neo4j successfully!")
    else:
        print("WARNING: Could not connect to Neo4j. Make sure Neo4j is running and configurations in .env are correct.")

    port = config.PORT
    print(f"Starting server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
