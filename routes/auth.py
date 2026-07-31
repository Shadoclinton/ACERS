from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app import mysql, bcrypt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form.get('role')
        password = request.form.get('password')

        if role == 'student':
            matric = request.form.get('matric_number', '').strip().upper()
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM students WHERE matric_number = %s", (matric,))
            user = cur.fetchone()
            cur.close()

            if user and bcrypt.check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['user_role'] = 'student'
                session['user_name'] = user['name']
                return redirect(url_for('student.dashboard'))
            flash('Invalid matric number or password.', 'error')

        elif role == 'admin':
            email = request.form.get('email', '').strip().lower()
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM admins WHERE email = %s", (email,))
            user = cur.fetchone()
            cur.close()

            if user and bcrypt.check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['user_role'] = 'admin'
                session['user_name'] = user['name']
                return redirect(url_for('admin.dashboard'))
            flash('Invalid email or password.', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
