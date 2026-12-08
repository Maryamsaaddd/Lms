
from flask import Blueprint, render_template, session, redirect, url_for

student = Blueprint('student', __name__)

@student.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    if session.get('role') != 'student':
        return redirect(url_for('admin.dashboard'))

    return render_template('student/dashboard.html')
