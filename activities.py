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


activities_bp = Blueprint(
    "activities",
    __name__,
    url_prefix="/activities"
)


def logged_in():
    return session.get("user_id") is not None


# =========================================================
# ACTIVITIES PAGE
# =========================================================

@activities_bp.route("/")
def activities():

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    activities = connection.execute(
        """
        SELECT
            activities.*,
            trips.trip_name,
            trips.destination
        FROM activities
        JOIN trips
            ON activities.trip_id = trips.id
        WHERE trips.user_id = ?
        ORDER BY activities.activity_date, activities.id
        """,
        (session["user_id"],)
    ).fetchall()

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

    return render_template(
        "activities.html",
        activities=activities,
        trips=trips
    )


# =========================================================
# ADD ACTIVITY
# =========================================================

@activities_bp.route("/add", methods=["POST"])
def add_activity():

    if not logged_in():
        return redirect(url_for("auth.login"))

    trip_id = request.form.get("trip_id")
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    location = request.form.get("location", "").strip()
    activity_date = request.form.get("activity_date", "")
    description = request.form.get("description", "").strip()
    cost = request.form.get("cost", "0")

    if not trip_id or not name:

        flash(
            "Trip and activity name are required.",
            "error"
        )

        return redirect(
            url_for("activities.activities")
        )

    try:
        cost = float(cost or 0)
    except ValueError:
        cost = 0

    connection = get_db_connection()

    trip = connection.execute(
        """
        SELECT id
        FROM trips
        WHERE id = ?
        AND user_id = ?
        """,
        (
            trip_id,
            session["user_id"]
        )
    ).fetchone()

    if trip is None:

        connection.close()

        flash(
            "Invalid trip selected.",
            "error"
        )

        return redirect(
            url_for("activities.activities")
        )

    connection.execute(
        """
        INSERT INTO activities (
            trip_id,
            name,
            category,
            location,
            activity_date,
            cost,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            trip_id,
            name,
            category,
            location,
            activity_date,
            cost,
            description
        )
    )

    connection.commit()

    connection.close()

    flash(
        "Activity added successfully.",
        "success"
    )

    return redirect(
        url_for("activities.activities")
    )


# =========================================================
# DELETE ACTIVITY
# =========================================================

@activities_bp.route(
    "/<int:activity_id>/delete",
    methods=["POST"]
)
def delete_activity(activity_id):

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    connection.execute(
        """
        DELETE FROM activities
        WHERE id = ?
        AND trip_id IN (
            SELECT id
            FROM trips
            WHERE user_id = ?
        )
        """,
        (
            activity_id,
            session["user_id"]
        )
    )

    connection.commit()

    connection.close()

    flash(
        "Activity deleted.",
        "success"
    )

    return redirect(
        url_for("activities.activities")
    )