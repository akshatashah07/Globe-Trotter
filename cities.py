from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for
)

from database.models import get_db_connection


cities_bp = Blueprint(
    "cities",
    __name__,
    url_prefix="/cities"
)


# =========================================================
# CITY LIST
# =========================================================

@cities_bp.route("/")
def cities():

    search = request.args.get(
        "search",
        ""
    ).strip()

    connection = get_db_connection()

    if search:

        cities = connection.execute(
            """
            SELECT *
            FROM cities
            WHERE name LIKE ?
               OR country LIKE ?
            ORDER BY name
            """,
            (
                "%" + search + "%",
                "%" + search + "%"
            )
        ).fetchall()

    else:

        cities = connection.execute(
            """
            SELECT *
            FROM cities
            ORDER BY name
            """
        ).fetchall()

    connection.close()

    return render_template(
        "cities.html",
        cities=cities,
        search=search
    )


# =========================================================
# CITY DETAILS
# =========================================================

@cities_bp.route("/<int:city_id>")
def city_details(city_id):

    connection = get_db_connection()

    city = connection.execute(
        """
        SELECT *
        FROM cities
        WHERE id = ?
        """,
        (city_id,)
    ).fetchone()

    connection.close()

    if city is None:

        return redirect(
            url_for("cities.cities")
        )

    return render_template(
        "city_details.html",
        city=city
    )