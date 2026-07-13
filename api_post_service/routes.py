import re
import uuid
from flask import Blueprint, request, jsonify
from db_service.database import run_query

post_bp = Blueprint("post_service", __name__)

# Regular expression to validate institutional email ending with @espe.edu.ec
EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@espe\.edu\.ec$"

def validate_email(email):
    return re.match(EMAIL_REGEX, email) is not None

@post_bp.route("/api/students", methods=["POST"])
def create_student():
    try:
        data = request.get_json() or {}
        nombre = data.get("nombre", "").strip()
        telefono = data.get("telefono", "").strip()
        email = data.get("email", "").strip().lower()
        carrera = data.get("carrera")
        semestre = data.get("semestre")

        # Validate required fields
        if not nombre or not telefono or not email:
            return jsonify({"error": "Fields 'nombre', 'telefono', and 'email' are required"}), 400

        # Validate email format
        if not validate_email(email):
            return jsonify({"error": "Email must be a valid institutional email ending in @espe.edu.ec"}), 400

        # Verify email uniqueness
        check_query = "MATCH (s:Student {email: $email}) RETURN s LIMIT 1"
        existing = run_query(check_query, {"email": email})
        if existing:
            return jsonify({"error": f"Student with email '{email}' is already registered"}), 400

        # Enforce defaults if empty or not provided
        if carrera is None or not str(carrera).strip():
            carrera = "Software"
        else:
            carrera = str(carrera).strip()

        if semestre is None or not str(semestre).strip():
            semestre = "Quinto semestre"
        else:
            semestre = str(semestre).strip()

        student_id = str(uuid.uuid4())

        # Cypher query to create the node
        query = """
        CREATE (s:Student {
            id: $id,
            nombre: $nombre,
            telefono: $telefono,
            carrera: $carrera,
            semestre: $semestre,
            email: $email
        })
        RETURN s {.*} as student
        """
        params = {
            "id": student_id,
            "nombre": nombre,
            "telefono": telefono,
            "carrera": carrera,
            "semestre": semestre,
            "email": email
        }
        records = run_query(query, params)
        if not records:
            return jsonify({"error": "Failed to create student node"}), 500

        return jsonify(records[0]["student"]), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@post_bp.route("/api/students/seed", methods=["POST"])
def seed_students():
    try:
        sample_students = [
            {
                "nombre": "Leonardo Galarza Lema",
                "telefono": "0987654321",
                "carrera": "Software",
                "semestre": "Quinto semestre",
                "email": "clgalarza@espe.edu.ec"
            },
            {
                "nombre": "Alejandro Obando",
                "telefono": "0999888777",
                "carrera": "Software",
                "semestre": "Quinto semestre",
                "email": "aaobando@espe.edu.ec"
            },
            {
                "nombre": "Maria Jose Espinosa",
                "telefono": "0991122334",
                "carrera": "Software",
                "semestre": "Sexto semestre",
                "email": "mjespinosa@espe.edu.ec"
            }
        ]

        seeded = []
        for s in sample_students:
            email = s["email"].lower()
            # Check if this student email is already registered
            check_query = "MATCH (st:Student {email: $email}) RETURN st LIMIT 1"
            existing = run_query(check_query, {"email": email})
            if not existing:
                student_id = str(uuid.uuid4())
                query = """
                CREATE (st:Student {
                    id: $id,
                    nombre: $nombre,
                    telefono: $telefono,
                    carrera: $carrera,
                    semestre: $semestre,
                    email: $email
                })
                RETURN st {.*} as student
                """
                params = {
                    "id": student_id,
                    "nombre": s["nombre"],
                    "telefono": s["telefono"],
                    "carrera": s["carrera"],
                    "semestre": s["semestre"],
                    "email": email
                }
                records = run_query(query, params)
                if records:
                    seeded.append(records[0]["student"])

        return jsonify({
            "message": f"Database seeded successfully. {len(seeded)} student nodes added.",
            "seeded_students": seeded
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
