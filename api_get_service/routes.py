from flask import Blueprint, jsonify
from db_service.database import run_query

get_bp = Blueprint("get_service", __name__)

@get_bp.route("/api/students", methods=["GET"])
def get_all_students():
    try:
        # Cypher query to retrieve all Student nodes ordered by name
        query = "MATCH (s:Student) RETURN s {.*} as student ORDER BY s.nombre ASC"
        records = run_query(query)
        # Extract the student dictionary from Cypher records
        students = [record["student"] for record in records if "student" in record]
        return jsonify(students), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@get_bp.route("/api/students/<string:student_id>", methods=["GET"])
def get_student_by_id(student_id):
    try:
        # Retrieve a single student by id
        query = "MATCH (s:Student {id: $id}) RETURN s {.*} as student"
        records = run_query(query, {"id": student_id})
        if not records:
            return jsonify({"error": "Student not found"}), 404
        student = records[0]["student"]
        return jsonify(student), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
