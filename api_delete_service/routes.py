from flask import Blueprint, jsonify
from db_service.database import run_query

delete_bp = Blueprint("delete_service", __name__)

@delete_bp.route("/api/students/<string:student_id>", methods=["DELETE"])
def delete_student(student_id):
    try:
        # Check if student exists
        check_query = "MATCH (s:Student {id: $id}) RETURN s LIMIT 1"
        existing = run_query(check_query, {"id": student_id})
        if not existing:
            return jsonify({"error": "Student not found"}), 404

        # Detach delete will remove the student node and any associated relationships
        delete_query = "MATCH (s:Student {id: $id}) DETACH DELETE s"
        run_query(delete_query, {"id": student_id})

        return jsonify({"message": "Student deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
