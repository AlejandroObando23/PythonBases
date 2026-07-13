# Student Management API (Neo4j Backend)

This project is a complete Python backend RESTful API built with **Flask** and **Neo4j** (Graph Database) for managing university student nodes. It replaces a legacy MongoDB setup with Neo4j while preserving the original RESTful architectural patterns, blueprints, and endpoint designs.

## Table of Contents
1. [Project Structure](#project-structure)
2. [Data Model](#data-model)
3. [Configuration (.env)](#configuration-env)
4. [Installation & Startup](#installation--startup)
5. [API Endpoint Documentation & Testing](#api-endpoint-documentation--testing)
    - [1. Root & Health Check](#1-root--health-check)
    - [2. Seed Database](#2-seed-database)
    - [3. List All Students](#3-list-all-students)
    - [4. Get Student by ID](#4-get-student-by-id)
    - [5. Create Student](#5-create-student)
    - [6. Update Student](#6-update-student)
    - [7. Delete Student](#7-delete-student)

---

## Project Structure

The project has been refactored into modular blueprints (microservices pattern inside a single unified app) for cleaner code organization:

```
c:\Users\PCL\Documents\PythonBases/
├── .env                    # Secure database environment credentials
├── requirements.txt        # Python external dependencies
├── config.py               # Application configuration loader
├── app.py                  # Main entry point (starts all services simultaneously)
├── README.md               # API documentation and testing guide
├── db_service/
│   ├── __init__.py
│   └── database.py         # Neo4j Driver connectivity & query execution helper
├── api_get_service/
│   ├── __init__.py
│   └── routes.py           # Blueprint for GET endpoints
├── api_post_service/
│   ├── __init__.py
│   └── routes.py           # Blueprint for POST endpoints
├── api_put_service/
│   ├── __init__.py
│   └── routes.py           # Blueprint for PUT endpoints
└── api_delete_service/
    ├── __init__.py
    └── routes.py           # Blueprint for DELETE endpoints
```

---

## Data Model

Each student node in the Neo4j graph contains the following properties:
- `id` (String): A unique identifier (automatically generated as a UUID during creation).
- `nombre` (String): Full name.
- `telefono` (String): Contact phone number.
- `carrera` (String): College degree/career. Defaults to `"Software"`.
- `semestre` (String): Current academic semester. Defaults to `"Quinto semestre"`.
- `email` (String): Institutional email format ending strictly with `@espe.edu.ec` (e.g., `clgalarza@espe.edu.ec`).

---

## Configuration (.env)

Database credentials must not be hardcoded. Create a `.env` file in the root of the project with the following keys:

```ini
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_secure_password
PORT=5000
```

---

## Installation & Startup

1. **Clone the repository** (if not already done).
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure your database**: Ensure Neo4j is running and verify the login credentials in `.env`.
4. **Start the API**: Run the single startup execution command:
   ```bash
   python app.py
   ```
   The Flask server will start and automatically check connectivity to your Neo4j instance.

---

## API Endpoint Documentation & Testing

You can use any API client (like Postman) or test directly in your command line with **cURL**.

### 1. Root & Health Check

* **GET /**
  Check if the API is active.
  ```bash
  curl -X GET http://localhost:5000/
  ```

* **GET /health-check**
  Verify API health and Neo4j database connectivity.
  ```bash
  curl -X GET http://localhost:5000/health-check
  ```

---

### 2. Seed Database

* **POST /api/students/seed**
  Populate your Neo4j database with sample student nodes if they do not already exist.
  ```bash
  curl -X POST http://localhost:5000/api/students/seed
  ```

---

### 3. List All Students

* **GET /api/students**
  Retrieve a JSON list of all registered student nodes, ordered alphabetically by name (`nombre`).
  ```bash
  curl -X GET http://localhost:5000/api/students
  ```

---

### 4. Get Student by ID

* **GET /api/students/\<student_id\>**
  Retrieve details of a single student by their unique `id` property.
  ```bash
  curl -X GET http://localhost:5000/api/students/replace-with-actual-uuid
  ```

---

### 5. Create Student

* **POST /api/students**
  Register a new student.
  
  *Headers:* `Content-Type: application/json`
  
  *Rules:*
  - `nombre`, `telefono`, and `email` are required.
  - `email` must end in `@espe.edu.ec` and must be unique.
  - `carrera` defaults to `"Software"` if not provided.
  - `semestre` defaults to `"Quinto semestre"` if not provided.

  *Example Request with Defaults:*
  ```bash
  curl -X POST http://localhost:5000/api/students \
       -H "Content-Type: application/json" \
       -d '{"nombre": "Cesar Galarza", "telefono": "0995544332", "email": "clgalarza@espe.edu.ec"}'
  ```

  *Example Request with Custom Semester & Career:*
  ```bash
  curl -X POST http://localhost:5000/api/students \
       -H "Content-Type: application/json" \
       -d '{"nombre": "Alejandro Obando", "telefono": "0999888777", "email": "aaobando@espe.edu.ec", "carrera": "Mecatronica", "semestre": "Octavo semestre"}'
  ```

  *Invalid Email Example (Returns 400 Bad Request):*
  ```bash
  curl -X POST http://localhost:5000/api/students \
       -H "Content-Type: application/json" \
       -d '{"nombre": "Juan Perez", "telefono": "0999000111", "email": "juanperez@gmail.com"}'
  ```

---

### 6. Update Student

* **PUT /api/students/\<student_id\>**
  Modify properties of an existing student.
  
  *Headers:* `Content-Type: application/json`
  
  *Rules:*
  - The node `id` cannot be modified.
  - If `email` is updated, it must be validated (`@espe.edu.ec`) and check for conflicts (uniqueness).

  *Example Update:*
  ```bash
  curl -X PUT http://localhost:5000/api/students/replace-with-actual-uuid \
       -H "Content-Type: application/json" \
       -d '{"telefono": "0999000000", "semestre": "Sexto semestre"}'
  ```

---

### 7. Delete Student

* **DELETE /api/students/\<student_id\>**
  Removes a student node from the database.
  ```bash
  curl -X DELETE http://localhost:5000/api/students/replace-with-actual-uuid
  ```