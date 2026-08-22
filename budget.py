from flask import Blueprint, render_template, session, redirect, url_for

from database.models import get_db_connection


budget_bp = Blueprint(
    "budget",
    __name__,
    url_prefix="/budget"
)


@budget_bp.route("/")
def budget():

    if not session.get("user_id"):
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
        ORDER BY activities.activity_date
        """,
        (session["user_id"],)
    ).fetchall()

    sections = connection.execute(
        """
        SELECT
            itinerary_sections.*,
            trips.trip_name
        FROM itinerary_sections
        JOIN trips
            ON itinerary_sections.trip_id = trips.id
        WHERE trips.user_id = ?
        ORDER BY itinerary_sections.start_date
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    total_trip_budget = sum(
        float(trip["budget"] or 0)
        for trip in trips
    )

    total_activity_cost = sum(
        float(activity["cost"] or 0)
        for activity in activities
    )

    total_section_budget = sum(
        float(section["budget"] or 0)
        for section in sections
    )

    total_budget_used = (
        total_activity_cost +
        total_section_budget
    )

    remaining_budget = (
        total_trip_budget -
        total_budget_used
    )

    return render_template(
        "budget.html",
        trips=trips,
        activities=activities,
        sections=sections,
        total_trip_budget=total_trip_budget,
        total_activity_cost=total_activity_cost,
        total_section_budget=total_section_budget,
        total_budget_used=total_budget_used,
        remaining_budget=remaining_budget
    )