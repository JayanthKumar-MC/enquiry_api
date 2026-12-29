from flask import Flask, request, jsonify
import sqlite3
import os
from schemas import Student
from pydantic import ValidationError

app = Flask(__name__)

# Inside Docker the folder /data exists (the Dockerfile makes it).
# On your laptop it does not, so students.db is made in the folder you run the program from.
DB = "/data/students.db" if os.path.isdir("/data") else "students.db"

DUPLICATE_ERRORS = {
    "unique_student_email": "email already exists",
    "unique_student_name": "name already exists"
}

def normalize_text(value):
    return value.strip().casefold() if value else value

def run_sql_query(sql , values=[], fetch = False):

    with sqlite3.connect(DB) as conn:

        conn.create_function(
            "normalize_text", 1,
            normalize_text, deterministic=True
        )

        conn.row_factory = sqlite3.Row
        result = conn.execute(sql, values)
        return [dict(row) for row in result.fetchall()] if fetch else result.lastrowid


run_sql_query("""CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name VARCHAR(100),
       email VARCHAR(100), course VARCHAR(100), status VARCHAR(100) default 'new' )""")

run_sql_query("""CREATE UNIQUE INDEX IF NOT EXISTS unique_student_email
    ON students(normalize_text(email))""")

##run_sql_query("""CREATE UNIQUE INDEX IF NOT EXISTS unique_student_name
##    ON students(normalize_text(name))""")

@app.get('/students')
def students():

    course = request.args.get("course")
    status = request.args.get("status")

    query = "SELECT * from students"
    conditions = []
    values = []

    if course is not None:
        conditions.append("course=?")
        values.append(course)
    if status is not None:
        conditions.append("status=?")
        values.append(status)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    print("Query", query)
    return jsonify(run_sql_query(query, values, fetch = True))

@app.post('/students')
def add_student():

    try:
        data = request.get_json(silent=True) 
    except RecursionError:
        return jsonify({"error": "Send a JSON body"}), 400
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON body"}), 400
    
    try:
        student = Student.model_validate(data)
    except ValidationError as e:
        error = e.errors(include_input=False)[0]

        if error["type"] == "string_unicode":
            return jsonify({"error": "Send a JSON body"}), 400
        if error["loc"]:
            field = error["loc"][0]
            return jsonify({"error": f"{field} is required"}), 400
        return jsonify({"error": "email is not valid"}), 400

    student_query = 'INSERT into students (name, email, course) VALUES (?,?,?)'
    try:
        student_id = run_sql_query(student_query, (student.name, student.email, student.course))
    except sqlite3.IntegrityError as e:
        for index, message in DUPLICATE_ERRORS.items():
            if f"index '{index}'" in str(e):
                return jsonify({"error": message}), 409

    return {'id' : student_id, 'message' : 'student_created'}, 201


@app.patch('/students/<int:student_id>')
def update_student(student_id):
    status = (request.get_json(silent=True) or {}).get('status')
    if status not in ('new', 'contacted', 'enrolled'):
        return {'error': 'Invalid status'}, 400
    if not run_sql_query('SELECT * FROM students WHERE id=?', (student_id,), True):
        return {'error': 'Student not found'}, 404
    run_sql_query('UPDATE students SET status=? WHERE id=?', (status, student_id))
    return {'message': 'Status updated'}

@app.get('/students/<int:student_id>')
def get_student_by_id(student_id):
    result = run_sql_query('SELECT * FROM students WHERE id=?', (student_id,), True)
    if not result:
        return jsonify({"message": "Student not found"}), 404
    return jsonify(result[0]), 200

@app.delete('/students/<int:student_id>')
def delete_student_by_id(student_id):
    result = run_sql_query('DELETE FROM students WHERE id=? RETURNING id', (student_id,), True)
    if not result:
        return jsonify({"message": "Student not found"}), 404
    return jsonify({"message": "Student deleted"}), 200


@app.get('/stats')
def stats():

    total = run_sql_query(
        "SELECT COUNT(*) AS total FROM students",
        fetch=True
    )[0]["total"]

    by_course = run_sql_query("""
        SELECT course, COUNT(*) AS count
        FROM students
        GROUP BY course
        ORDER BY count DESC, course ASC
    """, fetch=True)

    by_status = run_sql_query("""
        SELECT status, COUNT(*) AS count
        FROM students
        GROUP BY status
        ORDER BY status ASC
    """, fetch=True)

    return jsonify({
        "total": total,
        "by_course": by_course,
        "by_status": by_status
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
