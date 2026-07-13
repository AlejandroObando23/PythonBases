import re
from flask import Blueprint, request, jsonify
from db_service.database import run_query

put_bp = Blueprint("put_service", __name__)

EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@espe\.edu\.ec$"

def validate_email(email):
    return re.match(EMAIL_REGEX, email) is not None

@put_bp.route("/api/students/<string:student_id>", methods=["PUT"])
def update_student(student_id):
    try:
        # Check if the student exists
        check_exists = "MATCH (s:Student {id: $id}) RETURN s LIMIT 1"
        student_exists = run_query(check_exists, {"id": student_id})
        if not student_exists:
            return jsonify({"error": "Student not found"}), 404

        data = request.get_json() or {}
        # Ensure 'id' cannot be modified via PUT
        data.pop("id", None)

        if not data:
            return jsonify({"error": "No update fields provided"}), 400

        properties_to_update = {}

        if "nombre" in data:
            nombre = str(data["nombre"]).strip()
            if not nombre:
                return jsonify({"error": "nombre cannot be empty"}), 400
            properties_to_update["nombre"] = nombre

        if "telefono" in data:
            telefono = str(data["telefono"]).strip()
            if not telefono:
                return jsonify({"error": "telefono cannot be empty"}), 400
            properties_to_update["telefono"] = telefono

        if "email" in data:
            email = str(data["email"]).strip().lower()
            if not email:
                return jsonify({"error": "email cannot be empty"}), 400
            if not validate_email(email):
                return jsonify({"error": "Email must be a valid institutional email ending in @espe.edu.ec"}), 400
            
            # Check for email conflicts with other student nodes
            check_email = "MATCH (s:Student {email: $email}) WHERE s.id <> $id RETURN s LIMIT 1"
            email_exists = run_query(check_email, {"email": email, "id": student_id})
            if email_exists:
                return jsonify({"error": f"Student with email '{email}' is already registered"}), 400
            properties_to_update["email"] = email

        if "carrera" in data:
            carrera = str(data["carrera"]).strip()
            if not carrera:
                carrera = "Software"
            properties_to_update["carrera"] = carrera

        if "semestre" in data:
            semestre = str(data["semestre"]).strip()
            if not semestre:
                semestre = "Quinto semestre"
            properties_to_update["semestre"] = semestre

        if not properties_to_update:
            return jsonify({"error": "No valid fields to update"}), 400

        # Cypher query to perform dynamic updates
        query = """
        MATCH (s:Student {id: $id})
        SET s += $properties
        RETURN s {.*} as student
        """
        records = run_query(query, {"id": student_id, "properties": properties_to_update})
        if not records:
            return jsonify({"error": "Failed to update student node"}), 500

        return jsonify(records[0]["student"]), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
