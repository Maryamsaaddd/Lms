
from flask import Blueprint, render_template, session, redirect, url_for


# Create Admin Blueprint
# Flask will use the main project's templates folder.
admin = Blueprint(
    'admin',
    __name__
)


# ==========================================
# ADMIN DASHBOARD
# URL: http://127.0.0.1:5000/dashboard
# ==========================================

@admin.route('/dashboard')
def dashboard():

    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    # Only administrators can access this page
    if session.get('role') != 'admin':
        return redirect(url_for('facilities.classrooms'))

    return render_template(
        'dashboard.html',
        total_classrooms=0,
        total_users=0,
        total_bookings=0
    )


# ==========================================
# STAFF DIRECTORY
# URL: http://127.0.0.1:5000/staff
# ==========================================

@admin.route('/staff')
def staff_directory():

    # Check login
    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    # Check administrator role
    if session.get('role') != 'admin':
        return redirect(url_for('facilities.classrooms'))

    return render_template(
        'staff/directory.html',
        staff_members=[]
    )
