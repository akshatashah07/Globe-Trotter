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


shared_bp = Blueprint(
    "shared",
    __name__
)


def logged_in():
    return session.get("user_id") is not None


# =========================================================
# COMMUNITY
# =========================================================

@shared_bp.route("/community", methods=["GET", "POST"])
def community():

    if not logged_in():
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        content = request.form.get(
            "content",
            ""
        ).strip()

        destination = request.form.get(
            "destination",
            ""
        ).strip()

        category = request.form.get(
            "category",
            "Travel Experience"
        ).strip()

        if not title or not content:

            flash(
                "Please enter a title and your experience.",
                "error"
            )

        else:

            connection.execute(
                """
                INSERT INTO community_posts (
                    user_id,
                    title,
                    content,
                    destination,
                    category
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    title,
                    content,
                    destination,
                    category
                )
            )

            connection.commit()

            flash(
                "Your experience was shared with the community!",
                "success"
            )

    search = request.args.get(
        "search",
        ""
    ).strip()

    category_filter = request.args.get(
        "category",
        ""
    ).strip()

    query = """
        SELECT
            community_posts.*,
            users.first_name,
            users.last_name,
            users.username
        FROM community_posts
        JOIN users
            ON community_posts.user_id = users.id
        WHERE 1 = 1
    """

    parameters = []

    if search:

        query += """
            AND (
                community_posts.title LIKE ?
                OR community_posts.content LIKE ?
                OR community_posts.destination LIKE ?
            )
        """

        search_value = "%" + search + "%"

        parameters.extend([
            search_value,
            search_value,
            search_value
        ])

    if category_filter:

        query += """
            AND community_posts.category = ?
        """

        parameters.append(
            category_filter
        )

    query += """
        ORDER BY community_posts.created_at DESC
    """

    posts = connection.execute(
        query,
        parameters
    ).fetchall()

    categories = connection.execute(
        """
        SELECT DISTINCT category
        FROM community_posts
        WHERE category IS NOT NULL
        AND category != ''
        ORDER BY category
        """
    ).fetchall()

    connection.close()

    return render_template(
        "community.html",
        posts=posts,
        categories=categories,
        search=search,
        category_filter=category_filter
    )


# =========================================================
# CALENDAR
# =========================================================

@shared_bp.route("/calendar")
def calendar():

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

    events = connection.execute(
        """
        SELECT *
        FROM calendar_events
        WHERE user_id = ?
        ORDER BY event_date
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    return render_template(
        "calendar.html",
        trips=trips,
        activities=activities,
        events=events
    )


# =========================================================
# ADD CALENDAR EVENT
# =========================================================

@shared_bp.route(
    "/calendar/add",
    methods=["POST"]
)
def add_calendar_event():

    if not logged_in():
        return redirect(url_for("auth.login"))

    title = request.form.get(
        "title",
        ""
    ).strip()

    event_date = request.form.get(
        "event_date",
        ""
    )

    description = request.form.get(
        "description",
        ""
    ).strip()

    trip_id = request.form.get(
        "trip_id"
    )

    if not title or not event_date:

        flash(
            "Event title and date are required.",
            "error"
        )

        return redirect(
            url_for("shared.calendar")
        )

    connection = get_db_connection()

    connection.execute(
        """
        INSERT INTO calendar_events (
            user_id,
            trip_id,
            title,
            event_date,
            description
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            session["user_id"],
            trip_id if trip_id else None,
            title,
            event_date,
            description
        )
    )

    connection.commit()

    connection.close()

    flash(
        "Calendar event added.",
        "success"
    )

    return redirect(
        url_for("shared.calendar")
    )


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@shared_bp.route("/admin")
def admin():

    if not logged_in():
        return redirect(url_for("auth.login"))

    if not session.get("is_admin"):
        flash(
            "Admin access required.",
            "error"
        )

        return redirect(
            url_for("home")
        )

    connection = get_db_connection()

    users = connection.execute(
        """
        SELECT *
        FROM users
        ORDER BY created_at DESC
        """
    ).fetchall()

    trips = connection.execute(
        """
        SELECT
            trips.*,
            users.username,
            users.first_name,
            users.last_name
        FROM trips
        JOIN users
            ON trips.user_id = users.id
        ORDER BY trips.created_at DESC
        """
    ).fetchall()

    popular_cities = connection.execute(
        """
        SELECT
            destination,
            COUNT(*) AS trip_count
        FROM trips
        GROUP BY destination
        ORDER BY trip_count DESC
        LIMIT 10
        """
    ).fetchall()

    popular_activities = connection.execute(
        """
        SELECT
            category,
            COUNT(*) AS activity_count
        FROM activities
        WHERE category IS NOT NULL
        AND category != ''
        GROUP BY category
        ORDER BY activity_count DESC
        LIMIT 10
        """
    ).fetchall()

    total_users = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    total_trips = connection.execute(
        "SELECT COUNT(*) FROM trips"
    ).fetchone()[0]

    total_activities = connection.execute(
        "SELECT COUNT(*) FROM activities"
    ).fetchone()[0]

    total_posts = connection.execute(
        "SELECT COUNT(*) FROM community_posts"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "admin.html",
        users=users,
        trips=trips,
        popular_cities=popular_cities,
        popular_activities=popular_activities,
        total_users=total_users,
        total_trips=total_trips,
        total_activities=total_activities,
        total_posts=total_posts
    )