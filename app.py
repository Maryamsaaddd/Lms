import os

from flask import Flask
from modules.facilities.routes import facilities
from modules.authentication import authentication
from modules.staff.routes import staff
from modules.admin.routes import admin
from modules.student import student

app = Flask(__name__)
app.config["SECRET_KEY"] = "lms-development-secret-key-2026"
app.register_blueprint(facilities)
app.register_blueprint(authentication)
app.register_blueprint(staff)
app.register_blueprint(admin)
app.register_blueprint(student, url_prefix='/student')

@app.route("/")
def home():
    from flask import render_template, session, redirect, url_for

    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(debug=True)
