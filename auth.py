from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from database.models import get_db_connection


# =========================================================
# BLUEPRINT
# =========================================================

auth_bp = Blueprint(
    "auth",
    __name__
)


# =========================================================
# LOGIN
# =========================================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )


        # ---------------------------------------------
        # VALIDATION
        # ---------------------------------------------

        if not username or not password:

            flash(
                "Please enter username and password.",
                "error"
            )

            return render_template(
                "login.html"
            )


        # ---------------------------------------------
        # FIND USER
        # ---------------------------------------------

        connection = get_db_connection()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        connection.close()


        # ---------------------------------------------
        # CHECK LOGIN
        # ---------------------------------------------

        if user and user["password"] == password:

            session["user_id"] = user["id"]

            session["username"] = user["username"]

            session["is_admin"] = bool(
                user["is_admin"]
            )


            flash(
                "Login successful! Welcome to GlobeTrotter.",
                "success"
            )


            return redirect(
                url_for("home")
            )


        flash(
            "Invalid username or password.",
            "error"
        )


    return render_template(
        "login.html"
    )


# =========================================================
# REGISTER
# =========================================================

@auth_bp.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        # ---------------------------------------------
        # GET FORM DATA
        # ---------------------------------------------

        first_name = request.form.get(
            "first_name",
            ""
        ).strip()

        last_name = request.form.get(
            "last_name",
            ""
        ).strip()

        username = request.form.get(
            "username",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        city = request.form.get(
            "city",
            ""
        ).strip()

        country = request.form.get(
            "country",
            ""
        ).strip()

        additional_info = request.form.get(
            "additional_info",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )


        # ---------------------------------------------
        # REQUIRED FIELD VALIDATION
        # ---------------------------------------------

        if not first_name:

            flash(
                "Please enter your first name.",
                "error"
            )

            return render_template(
                "register.html"
            )


        if not last_name:

            flash(
                "Please enter your last name.",
                "error"
            )

            return render_template(
                "register.html"
            )


        if not username:

            flash(
                "Please enter a username.",
                "error"
            )

            return render_template(
                "register.html"
            )


        if not email:

            flash(
                "Please enter your email address.",
                "error"
            )

            return render_template(
                "register.html"
            )


        if not password:

            flash(
                "Please create a password.",
                "error"
            )

            return render_template(
                "register.html"
            )


        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return render_template(
                "register.html"
            )


        # ---------------------------------------------
        # SAVE USER
        # ---------------------------------------------

        connection = get_db_connection()


        try:

            connection.execute(
                """
                INSERT INTO users (
                    username,
                    password,
                    first_name,
                    last_name,
                    email,
                    phone,
                    city,
                    country,
                    additional_info
                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    username,
                    password,
                    first_name,
                    last_name,
                    email,
                    phone,
                    city,
                    country,
                    additional_info
                )
            )


            connection.commit()


            flash(
                "Registration successful! Please login.",
                "success"
            )


            return redirect(
                url_for("auth.login")
            )


        except Exception as error:

            connection.rollback()


            error_message = str(error).lower()


            if "username" in error_message:

                flash(
                    "Username already exists.",
                    "error"
                )


            elif "email" in error_message:

                flash(
                    "Email address is already registered.",
                    "error"
                )


            else:

                flash(
                    "Registration failed. Please try again.",
                    "error"
                )


        finally:

            connection.close()


    return render_template(
        "register.html"
    )


# =========================================================
# LOGOUT
# =========================================================

@auth_bp.route("/logout")
def logout():

    session.clear()


    flash(
        "You have been logged out.",
        "success"
    )


    return redirect(
        url_for("auth.login")
    )