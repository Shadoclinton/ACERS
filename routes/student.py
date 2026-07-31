from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app import mysql
from functools import wraps

student_bp = Blueprint('student', __name__)

def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('user_role') != 'student':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@student_bp.route('/dashboard')
@student_required
def dashboard():
    student_id = session['user_id']
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT c.id, c.course_code, c.course_title, c.instructor_name, c.semester,
               (SELECT COUNT(*) FROM responses r WHERE r.student_id = %s AND r.course_id = c.id) as submitted
        FROM courses c
        JOIN enrollments e ON e.course_id = c.id
        WHERE e.student_id = %s
    """, (student_id, student_id))
    courses = cur.fetchall()

    cur.execute("SELECT COUNT(*) as total FROM enrollments WHERE student_id = %s", (student_id,))
    total_courses = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) as done FROM responses WHERE student_id = %s", (student_id,))
    completed = cur.fetchone()['done']

    cur.close()
    return render_template('student/dashboard.html',
                           courses=courses,
                           total_courses=total_courses,
                           completed=completed,
                           pending=total_courses - completed)

@student_bp.route('/evaluate/<int:course_id>', methods=['GET', 'POST'])
@student_required
def evaluate(course_id):
    student_id = session['user_id']
    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM enrollments WHERE student_id = %s AND course_id = %s", (student_id, course_id))
    if not cur.fetchone():
        cur.close()
        flash('You are not enrolled in this course.', 'error')
        return redirect(url_for('student.dashboard'))

    cur.execute("SELECT * FROM responses WHERE student_id = %s AND course_id = %s", (student_id, course_id))
    if cur.fetchone():
        cur.close()
        flash('You have already submitted an evaluation for this course.', 'info')
        return redirect(url_for('student.dashboard'))

    cur.execute("SELECT * FROM courses WHERE id = %s", (course_id,))
    course = cur.fetchone()

    if request.method == 'POST':
        scores = []
        for i in range(1, 9):
            val = request.form.get(f'q{i}')
            if not val or not val.isdigit() or int(val) not in range(1, 6):
                flash('Please answer all questions.', 'error')
                cur.close()
                return render_template('student/evaluate.html', course=course)
            scores.append(int(val))

        comment = request.form.get('comment', '').strip()

        cur.execute("""
            INSERT INTO responses (student_id, course_id, q1_score, q2_score, q3_score, q4_score,
                                   q5_score, q6_score, q7_score, q8_score, comment)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (student_id, course_id, *scores, comment))
        mysql.connection.commit()
        cur.close()
        flash('Evaluation submitted successfully. Thank you!', 'success')
        return redirect(url_for('student.dashboard'))

    cur.close()
    return render_template('student/evaluate.html', course=course)
