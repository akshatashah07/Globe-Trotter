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


profile_bp = Blueprint(
    "profile",
    __name__,
    url_prefix="/profile"
)


# =========================================================
# PROFILE PAGE
# =========================================================

@profile_bp.route("/")
def profile():

    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    trips = connection.execute(
        """
        SELECT *
        FROM trips
        WHERE user_id = ?
        ORDER BY start_date
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    return render_template(
        "profile.html",
        user=user,
        trips=trips
    )


# =========================================================
# EDIT PROFILE
# =========================================================

@profile_bp.route(
    "/edit",
    methods=["GET", "POST"]
)
def edit_profile():

    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    if user is None:

        connection.close()

        session.clear()

        return redirect(
            url_for("auth.login")
        )

    if request.method == "POST":

        first_name = request.form.get(
            "first_name",
            ""
        ).strip()

        last_name = request.form.get(
            "last_name",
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

        if not first_name or not last_name or not email:

            flash(
                "First name, last name and email are required.",
                "error"
            )

            connection.close()

            return render_template(
                "edit_profile.html",
                user=user
            )

        try:

            connection.execute(
                """
                UPDATE users

                SET
                    first_name = ?,
                    last_name = ?,
                    email = ?,
                    phone = ?,
                    city = ?,
                    country = ?,
                    additional_info = ?

                WHERE id = ?
                """,
                (
                    first_name,
                    last_name,
                    email,
                    phone,
                    city,
                    country,
                    additional_info,
                    session["user_id"]
                )
            )

            connection.commit()

            flash(
                "Profile updated successfully.",
                "success"
            )

            connection.close()

            return redirect(
                url_for("profile.profile")
            )

        except Exception:

            connection.rollback()

            flash(
                "Unable to update profile. Email may already be in use.",
                "error"
            )

    connection.close()

    return render_template(
        "edit_profile.html",
        user=user
    )