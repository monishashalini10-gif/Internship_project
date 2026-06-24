from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import logging
from calculations import process_analytics

app = Flask(__name__)

os.makedirs('logs', exist_ok=True)
logging.basicConfig(filename='logs/app.log', level=logging.INFO, format='%(asctime)s - %(message)s')
DB_FOLDER = 'db'
DB_FILE = os.path.join(DB_FOLDER, 'students.db')
os.makedirs(DB_FOLDER, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('PRAGMA foreign_keys = ON;')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            gender TEXT, 
            department TEXT, 
            year TEXT, 
            section TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_rel_id TEXT UNIQUE NOT NULL,
            maths REAL, physics REAL, chemistry REAL, english REAL, cs REAL,
            attendance REAL, study_hours REAL, assignment REAL, internal REAL,
            total REAL, average REAL, grade TEXT, result TEXT,
            FOREIGN KEY (student_rel_id) REFERENCES students (student_id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute('PRAGMA foreign_keys = ON;')
    conn.row_factory = sqlite3.Row
    return conn

def calculate_metrics(data):
    maths, phy, chem, eng, cs = float(data['maths']), float(data['physics']), float(data['chemistry']), float(data['english']), float(data['cs'])
    total = maths + phy + chem + eng + cs
    average = total / 5
    result = "Pass" if all(score >= 40 for score in [maths, phy, chem, eng, cs]) else "Fail"

    if average >= 90: grade = "A+"
    elif average >= 80: grade = "A"
    elif average >= 70: grade = "B"
    elif average >= 60: grade = "C"
    elif average >= 50: grade = "D"
    else: grade = "F"

    return total, average, grade, result

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/students', methods=['GET', 'POST'])
def handle_students():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        data = request.json
        try:
            total, avg, grade, result = calculate_metrics(data)
            
            # Upsert into Demographics Table
            cursor.execute('''
                INSERT INTO students (student_id, name, gender, department, year, section)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_id) DO UPDATE SET
                    name=excluded.name,
                    gender=excluded.gender,
                    department=excluded.department,
                    year=excluded.year,
                    section=excluded.section
            ''', (data['student_id'], data['name'], data['gender'], data['department'], data['year'], data['section']))
            
            # Upsert into Marks Table
            cursor.execute('''
                INSERT INTO marks (
                    student_rel_id, maths, physics, chemistry, english, cs, 
                    attendance, study_hours, assignment, internal, total, average, grade, result
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_rel_id) DO UPDATE SET
                    maths=excluded.maths, physics=excluded.physics, chemistry=excluded.chemistry,
                    english=excluded.english, cs=excluded.cs, attendance=excluded.attendance,
                    study_hours=excluded.study_hours, assignment=excluded.assignment, internal=excluded.internal,
                    total=excluded.total, average=excluded.average, grade=excluded.grade, result=excluded.result
            ''', (
                data['student_id'], data['maths'], data['physics'], data['chemistry'], data['english'], data['cs'],
                data['attendance'], data['study_hours'], data['assignment'], data['internal'],
                total, avg, grade, result
            ))
            
            conn.commit()
            return jsonify({'status': 'success'}), 201
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)}), 400
        finally:
            conn.close()

    elif request.method == 'GET':
        cursor.execute('''
            SELECT s.id, s.student_id, s.name, s.gender, s.department, s.year, s.section,
                   m.maths, m.physics, m.chemistry, m.english, m.cs,
                   m.attendance, m.study_hours, m.assignment, m.internal,
                   m.total, m.average, m.grade, m.result
            FROM students s
            JOIN marks m ON s.student_id = m.student_rel_id
        ''')
        students = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(students), 200

@app.route('/api/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'}), 200

@app.route('/api/students/all', methods=['DELETE'])
def delete_all_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students')
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'}), 200

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT s.*, m.* FROM students s 
        JOIN marks m ON s.student_id = m.student_rel_id
    ''')
    students = [dict(row) for row in cursor.fetchall()]
    conn.close()
    analytics_data = process_analytics(students)
    return jsonify(analytics_data), 200

@app.route('/api/system/logs', methods=['GET'])
def get_system_logs():
    log_path = 'logs/app.log'
    if not os.path.exists(log_path):
        return jsonify([])
    with open(log_path, 'r') as f:
        # Get the last 30 log lines to display
        lines = f.readlines()[-30:]
    return jsonify(lines[::-1]) # Reverse to show newest logs first

if __name__ == '__main__':
    app.run(host='localhost', port=5012, debug=True)