import os

from dotenv import load_dotenv
from flask import Flask

from modules.facilities.routes import facilities
from modules.authentication import authentication
from modules.community.routes import community
from modules.staff.routes import staff
from modules.admin.routes import admin
from modules.student import student
from modules.curriculum.routes import curriculum
from modules.community.routes import community

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing. Please set it in your .env file.")

# Register application modules
app.register_blueprint(facilities)
app.register_blueprint(authentication)
app.register_blueprint(community)
app.register_blueprint(staff)
app.register_blueprint(admin)
app.register_blueprint(student, url_prefix="/student")
app.register_blueprint(curriculum)
app.register_blueprint(community)


@app.route("/")
def home():
    from flask import render_template, session, redirect, url_for

    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)
