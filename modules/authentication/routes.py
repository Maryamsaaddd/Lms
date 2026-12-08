from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import get_db_connection
from werkzeug.security import check_password_hash, generate_password_hash

from models import user

authentication = Blueprint('authentication', __name__)

@authentication.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",(email,)
        )

        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['role'] = user['role']

            if user['role'] == 'admin':
              return redirect(url_for('admin.dashboard'))

            if user['role'] == 'student':
                return redirect(url_for('student.dashboard'))

            return redirect(url_for('facilities.classrooms'))

        flash('Invalid email or password')

    return render_template('facilities/login.html')


@authentication.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('authentication.login'))
