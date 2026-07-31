from flask import Flask, g
from flask_bcrypt import Bcrypt
from flask_session import Session
import pymysql
import pymysql.cursors
import os

bcrypt = Bcrypt()

DB_CONFIG = {
    'host': os.environ.get('MYSQL_HOST', 'localhost'),
    'user': os.environ.get('MYSQL_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD', ''),
    'database': os.environ.get('MYSQL_DB', 'acers_db'),
    'cursorclass': pymysql.cursors.DictCursor,
    'autocommit': False,
}

class MySQLWrapper:
    def get_connection(self):
        if 'db_conn' not in g or not g.db_conn.open:
            g.db_conn = pymysql.connect(**DB_CONFIG)
        return g.db_conn

    @property
    def connection(self):
        return self.get_connection()

mysql = MySQLWrapper()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'acers-secret-key-change-in-production')
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['SESSION_PERMANENT'] = False

    bcrypt.init_app(app)
    Session(app)

    @app.teardown_appcontext
    def close_db(error):
        conn = g.pop('db_conn', None)
        if conn is not None:
            conn.close()

    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)