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


trips_bp = Blueprint(
    "trips",
    __name__,
    url_prefix="/trips"
)


# =========================================================
# LOGIN CHECK
# =========================================================

def logged_in():

    return session.get("user_id") is not None


# =========================================================
# MY TRIPS
# =========================================================

@trips_bp.route("/")
def trips():

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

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
        "trips.html",
        trips=trips
    )


# =========================================================
# CREATE NEW TRIP
# =========================================================

@trips_bp.route("/create", methods=["GET", "POST"])
def create_trip():

    if not logged_in():
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        trip_name = request.form.get(
            "trip_name",
            ""
        ).strip()

        destination = request.form.get(
            "destination",
            ""
        ).strip()

        start_date = request.form.get(
            "start_date",
            ""
        )

        end_date = request.form.get(
            "end_date",
            ""
        )

        budget = request.form.get(
            "budget",
            "0"
        )

        if not trip_name:
            trip_name = destination or "My Trip"

        if not destination:

            flash(
                "Please enter a destination.",
                "error"
            )

            return render_template(
                "index.html"
            )

        try:
            budget = float(budget or 0)
        except ValueError:
            budget = 0

        connection = get_db_connection()

        connection.execute(
            """
            INSERT INTO trips (
                user_id,
                trip_name,
                destination,
                start_date,
                end_date,
                budget,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                trip_name,
                destination,
                start_date,
                end_date,
                budget,
                "upcoming"
            )
        )

        connection.commit()

        trip_id = connection.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]

        connection.close()

        flash(
            "Trip created successfully!",
            "success"
        )

        return redirect(
            url_for(
                "trips.itinerary",
                trip_id=trip_id
            )
        )

    return render_template(
        "index.html"
    )


# =========================================================
# ITINERARY
# =========================================================

@trips_bp.route("/<int:trip_id>/itinerary")
def itinerary(trip_id):

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    trip = connection.execute(
        """
        SELECT *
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
            "Trip not found.",
            "error"
        )

        return redirect(
            url_for("trips.trips")
        )

    sections = connection.execute(
        """
        SELECT *
        FROM itinerary_sections
        WHERE trip_id = ?
        ORDER BY start_date, id
        """,
        (trip_id,)
    ).fetchall()

    activities = connection.execute(
        """
        SELECT *
        FROM activities
        WHERE trip_id = ?
        ORDER BY activity_date, id
        """,
        (trip_id,)
    ).fetchall()

    connection.close()

    return render_template(
        "itinerary.html",
        trip=trip,
        sections=sections,
        activities=activities
    )


# =========================================================
# ADD ITINERARY SECTION
# =========================================================

@trips_bp.route(
    "/<int:trip_id>/add-section",
    methods=["POST"]
)
def add_section(trip_id):

    if not logged_in():
        return redirect(url_for("auth.login"))

    title = request.form.get(
        "title",
        ""
    ).strip()

    section_type = request.form.get(
        "section_type",
        "Travel"
    ).strip()

    start_date = request.form.get(
        "start_date",
        ""
    )

    end_date = request.form.get(
        "end_date",
        ""
    )

    details = request.form.get(
        "details",
        ""
    ).strip()

    budget = request.form.get(
        "budget",
        "0"
    )

    if not title:

        flash(
            "Please enter a section title.",
            "error"
        )

        return redirect(
            url_for(
                "trips.itinerary",
                trip_id=trip_id
            )
        )

    try:
        budget = float(budget or 0)
    except ValueError:
        budget = 0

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
            "Trip not found.",
            "error"
        )

        return redirect(
            url_for("trips.trips")
        )

    connection.execute(
        """
        INSERT INTO itinerary_sections (
            trip_id,
            title,
            section_type,
            start_date,
            end_date,
            budget,
            details
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            trip_id,
            title,
            section_type,
            start_date,
            end_date,
            budget,
            details
        )
    )

    connection.commit()

    connection.close()

    flash(
        "Itinerary section added.",
        "success"
    )

    return redirect(
        url_for(
            "trips.itinerary",
            trip_id=trip_id
        )
    )


# =========================================================
# DELETE TRIP
# =========================================================

@trips_bp.route(
    "/<int:trip_id>/delete",
    methods=["POST"]
)
def delete_trip(trip_id):

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    connection.execute(
        """
        DELETE FROM trips
        WHERE id = ?
        AND user_id = ?
        """,
        (
            trip_id,
            session["user_id"]
        )
    )

    connection.commit()

    connection.close()

    flash(
        "Trip deleted successfully.",
        "success"
    )

    return redirect(
        url_for("trips.trips")
    )