import os

from flask import Flask

from modules.facilities.routes import facilities

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.register_blueprint(facilities)

@app.route("/")
def home():
    return "LMS Application Running!"

if __name__ == "__main__":
    app.run(debug=True)
