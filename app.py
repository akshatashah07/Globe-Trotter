from flask import Flask, render_template, session, redirect, url_for

from database.models import init_db

from routes.auth import auth_bp
from routes.activities import activities_bp
from routes.budget import budget_bp
from routes.cities import cities_bp
from routes.profile import profile_bp
from routes.shared import shared_bp
from routes.trips import trips_bp


# =========================================================
# CREATE FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# SECRET KEY
# =========================================================

app.secret_key = "globetrotter-secret-key-change-later"


# =========================================================
# INITIALIZE DATABASE
# =========================================================

init_db()


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# DASHBOARD REDIRECT
# =========================================================

@app.route("/dashboard")
def dashboard():

    if not session.get("user_id"):

        return redirect(
            url_for("auth.login")
        )

    return redirect(
        url_for("home")
    )


# =========================================================
# REGISTER BLUEPRINTS
# =========================================================

app.register_blueprint(
    auth_bp
)

app.register_blueprint(
    activities_bp
)

app.register_blueprint(
    budget_bp
)

app.register_blueprint(
    cities_bp
)

app.register_blueprint(
    profile_bp
)

app.register_blueprint(
    shared_bp
)

app.register_blueprint(
    trips_bp
)


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )