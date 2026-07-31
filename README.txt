ACERS — Automated Course Evaluation and Reporting System
=========================================================

SETUP INSTRUCTIONS
------------------

1. DATABASE
   - Install MySQL and create the database:
     mysql -u root -p < schema.sql

2. PYTHON ENVIRONMENT
   - Python 3.10+ required
   pip install -r requirements.txt

3. ENVIRONMENT VARIABLES (optional, defaults shown)
   SECRET_KEY=acers-secret-key-change-in-production
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=
   MYSQL_DB=acers_db

4. RUN
   python app.py

   The app runs at http://127.0.0.1:5000

DEFAULT ADMIN LOGIN
-------------------
Email:    admin@acers.edu
Password: admin123

(Change this immediately after first login via the database)

FILE STRUCTURE
--------------
acers/
├── app.py                        Main Flask application
├── requirements.txt              Python dependencies
├── schema.sql                    MySQL database schema
├── routes/
│   ├── __init__.py
│   ├── auth.py                   Login / logout
│   ├── student.py                Student dashboard & evaluation
│   └── admin.py                  Admin dashboard, students, courses, reports
└── templates/
    ├── base.html                 Shared layout (sidebar, topbar, styles)
    ├── login.html                Login page
    ├── student/
    │   ├── dashboard.html        Student course list
    │   └── evaluate.html        Likert evaluation form
    └── admin/
        ├── dashboard.html        Analytics overview + charts
        ├── students.html         Student CRUD + enrollment
        ├── courses.html          Course CRUD
        └── reports.html          Per-course reports + radar charts + CSV export

FEATURES
--------
- Role-based login (Student / Admin)
- Student: view enrolled courses, submit one evaluation per course
- Admin: add/delete students and courses, enroll students, view dashboard analytics
- Likert scale (1–5) across 8 evaluation questions
- Fully anonymous responses (student ID never exposed in reports)
- Chart.js visualizations: bar chart (Q scores), doughnut (distribution), radar (per-course)
- CSV export of all report data
- Responsive design (mobile-friendly sidebar)
- bcrypt password hashing
- One-submission enforcement at both backend and database level
