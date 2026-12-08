
from flask import Blueprint, render_template, session, redirect, url_for

admin = Blueprint(
    'admin',
    __name__,
    template_folder='../../templates'
)

@admin.route('/dashboard')
def dashboard():

    # Require login
    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    # Only admins can access this page
    if session.get('role') != 'admin':
        return redirect(url_for('facilities.classrooms'))

    return render_template('dashboard.html')
