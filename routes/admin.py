from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from app import mysql, bcrypt
from functools import wraps
import csv
import io

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('user_role') != 'admin':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) as count FROM students")
    total_students = cur.fetchone()['count']

    cur.execute("SELECT COUNT(*) as count FROM courses")
    total_courses = cur.fetchone()['count']

    cur.execute("SELECT COUNT(*) as count FROM responses")
    total_responses = cur.fetchone()['count']

    cur.execute("SELECT COUNT(*) as count FROM enrollments")
    total_enrollments = cur.fetchone()['count']

    completion_rate = round((total_responses / total_enrollments * 100), 1) if total_enrollments > 0 else 0

    cur.execute("""
        SELECT c.course_code, c.course_title, c.instructor_name,
               COUNT(r.id) as response_count,
               ROUND(AVG(r.overall_score), 2) as avg_score
        FROM courses c
        LEFT JOIN responses r ON r.course_id = c.id
        GROUP BY c.id
        ORDER BY avg_score DESC
        LIMIT 5
    """)
    top_courses = cur.fetchall()

    cur.execute("""
        SELECT 
            ROUND(AVG(q1_score), 2) as q1,
            ROUND(AVG(q2_score), 2) as q2,
            ROUND(AVG(q3_score), 2) as q3,
            ROUND(AVG(q4_score), 2) as q4,
            ROUND(AVG(q5_score), 2) as q5,
            ROUND(AVG(q6_score), 2) as q6,
            ROUND(AVG(q7_score), 2) as q7,
            ROUND(AVG(q8_score), 2) as q8
        FROM responses
    """)
    question_avgs = cur.fetchone()

    cur.execute("""
        SELECT overall_score,
               CASE
                   WHEN overall_score >= 4.5 THEN 'Excellent'
                   WHEN overall_score >= 3.5 THEN 'Good'
                   WHEN overall_score >= 2.5 THEN 'Average'
                   ELSE 'Poor'
               END as category
        FROM responses
    """)
    dist_rows = cur.fetchall()
    distribution = {'Excellent': 0, 'Good': 0, 'Average': 0, 'Poor': 0}
    for row in dist_rows:
        distribution[row['category']] += 1

    cur.close()
    return render_template('admin/dashboard.html',
                           total_students=total_students,
                           total_courses=total_courses,
                           total_responses=total_responses,
                           completion_rate=completion_rate,
                           top_courses=top_courses,
                           question_avgs=question_avgs,
                           distribution=distribution)

@admin_bp.route('/students')
@admin_required
def students():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT s.*, COUNT(e.id) as enrolled_count,
               COUNT(r.id) as response_count
        FROM students s
        LEFT JOIN enrollments e ON e.student_id = s.id
        LEFT JOIN responses r ON r.student_id = s.id
        GROUP BY s.id
        ORDER BY s.created_at DESC
    """)
    students = cur.fetchall()
    cur.close()
    return render_template('admin/students.html', students=students)

@admin_bp.route('/students/add', methods=['POST'])
@admin_required
def add_student():
    name = request.form.get('name', '').strip()
    matric = request.form.get('matric_number', '').strip().upper()
    email = request.form.get('email', '').strip()
    department = request.form.get('department', '').strip()
    level = request.form.get('level', '').strip()
    password = request.form.get('password', '').strip()

    if not all([name, matric, password]):
        flash('Name, matric number, and password are required.', 'error')
        return redirect(url_for('admin.students'))

    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    cur = mysql.connection.cursor()
    try:
        cur.execute("""
            INSERT INTO students (name, matric_number, email, department, level, password_hash)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, matric, email, department, level, hashed))
        mysql.connection.commit()
        flash('Student added successfully.', 'success')
    except Exception:
        flash('Matric number already exists.', 'error')
    finally:
        cur.close()

    return redirect(url_for('admin.students'))

@admin_bp.route('/students/delete/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM students WHERE id = %s", (student_id,))
    mysql.connection.commit()
    cur.close()
    flash('Student removed.', 'success')
    return redirect(url_for('admin.students'))

@admin_bp.route('/courses')
@admin_required
def courses():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.*, COUNT(DISTINCT e.student_id) as enrolled_count,
               COUNT(DISTINCT r.id) as response_count,
               ROUND(AVG(r.overall_score), 2) as avg_score
        FROM courses c
        LEFT JOIN enrollments e ON e.course_id = c.id
        LEFT JOIN responses r ON r.course_id = c.id
        GROUP BY c.id
        ORDER BY c.created_at DESC
    """)
    courses = cur.fetchall()
    cur.close()
    return render_template('admin/courses.html', courses=courses)

@admin_bp.route('/courses/add', methods=['POST'])
@admin_required
def add_course():
    code = request.form.get('course_code', '').strip().upper()
    title = request.form.get('course_title', '').strip()
    department = request.form.get('department', '').strip()
    semester = request.form.get('semester', '').strip()
    year = request.form.get('academic_year', '').strip()
    instructor = request.form.get('instructor_name', '').strip()

    if not all([code, title]):
        flash('Course code and title are required.', 'error')
        return redirect(url_for('admin.courses'))

    cur = mysql.connection.cursor()
    try:
        cur.execute("""
            INSERT INTO courses (course_code, course_title, department, semester, academic_year, instructor_name)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (code, title, department, semester, year, instructor))
        mysql.connection.commit()
        flash('Course added successfully.', 'success')
    except Exception:
        flash('Course code already exists.', 'error')
    finally:
        cur.close()

    return redirect(url_for('admin.courses'))

@admin_bp.route('/courses/delete/<int:course_id>', methods=['POST'])
@admin_required
def delete_course(course_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM courses WHERE id = %s", (course_id,))
    mysql.connection.commit()
    cur.close()
    flash('Course removed.', 'success')
    return redirect(url_for('admin.courses'))

@admin_bp.route('/enroll', methods=['POST'])
@admin_required
def enroll():
    student_id = request.form.get('student_id')
    course_id = request.form.get('course_id')
    cur = mysql.connection.cursor()
    try:
        cur.execute("INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)", (student_id, course_id))
        mysql.connection.commit()
        flash('Student enrolled successfully.', 'success')
    except Exception:
        flash('Student is already enrolled in this course.', 'error')
    finally:
        cur.close()
    return redirect(url_for('admin.students'))

@admin_bp.route('/reports')
@admin_required
def reports():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.course_code, c.course_title, c.instructor_name, c.semester, c.academic_year,
               COUNT(r.id) as response_count,
               ROUND(AVG(r.overall_score), 2) as avg_score,
               ROUND(AVG(r.q1_score), 2) as q1,
               ROUND(AVG(r.q2_score), 2) as q2,
               ROUND(AVG(r.q3_score), 2) as q3,
               ROUND(AVG(r.q4_score), 2) as q4,
               ROUND(AVG(r.q5_score), 2) as q5,
               ROUND(AVG(r.q6_score), 2) as q6,
               ROUND(AVG(r.q7_score), 2) as q7,
               ROUND(AVG(r.q8_score), 2) as q8
        FROM courses c
        LEFT JOIN responses r ON r.course_id = c.id
        GROUP BY c.id
        ORDER BY avg_score DESC
    """)
    report_data = cur.fetchall()
    cur.close()
    return render_template('admin/reports.html', report_data=report_data)

@admin_bp.route('/courses_json')
@admin_required
def courses_json():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, course_code, course_title FROM courses ORDER BY course_code")
    courses = cur.fetchall()
    cur.close()
    return jsonify(courses)

@admin_bp.route('/reports/export')
@admin_required
def export_csv():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.course_code, c.course_title, c.instructor_name, c.semester, c.academic_year,
               COUNT(r.id) as response_count,
               ROUND(AVG(r.overall_score), 2) as avg_score,
               ROUND(AVG(r.q1_score), 2) as q1, ROUND(AVG(r.q2_score), 2) as q2,
               ROUND(AVG(r.q3_score), 2) as q3, ROUND(AVG(r.q4_score), 2) as q4,
               ROUND(AVG(r.q5_score), 2) as q5, ROUND(AVG(r.q6_score), 2) as q6,
               ROUND(AVG(r.q7_score), 2) as q7, ROUND(AVG(r.q8_score), 2) as q8
        FROM courses c
        LEFT JOIN responses r ON r.course_id = c.id
        GROUP BY c.id
    """)
    rows = cur.fetchall()
    cur.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Course Code', 'Course Title', 'Instructor', 'Semester', 'Year',
                     'Responses', 'Avg Score', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8'])
    for row in rows:
        writer.writerow([row['course_code'], row['course_title'], row['instructor_name'],
                         row['semester'], row['academic_year'], row['response_count'],
                         row['avg_score'], row['q1'], row['q2'], row['q3'], row['q4'],
                         row['q5'], row['q6'], row['q7'], row['q8']])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=acers_report.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response
