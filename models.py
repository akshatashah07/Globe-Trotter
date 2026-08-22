import sqlite3
import os


# =========================================================
# DATABASE LOCATION
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATABASE = os.path.join(
    BASE_DIR,
    "globetrotter.db"
)


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():

    connection = sqlite3.connect(
        DATABASE
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def init_db():

    connection = get_db_connection()


    # =====================================================
    # USERS
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL,

            first_name TEXT NOT NULL,

            last_name TEXT NOT NULL,

            email TEXT UNIQUE NOT NULL,

            phone TEXT,

            city TEXT,

            country TEXT,

            additional_info TEXT,

            is_admin INTEGER DEFAULT 0,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # =====================================================
    # TRIPS
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS trips (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            trip_name TEXT NOT NULL,

            destination TEXT NOT NULL,

            start_date TEXT,

            end_date TEXT,

            budget REAL DEFAULT 0,

            status TEXT DEFAULT 'upcoming',

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE

        )
    """)


    # =====================================================
    # ITINERARY SECTIONS
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS itinerary_sections (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            trip_id INTEGER NOT NULL,

            title TEXT NOT NULL,

            section_type TEXT,

            start_date TEXT,

            end_date TEXT,

            budget REAL DEFAULT 0,

            details TEXT,

            FOREIGN KEY (trip_id)
                REFERENCES trips(id)
                ON DELETE CASCADE

        )
    """)


    # =====================================================
    # ACTIVITIES
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS activities (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            trip_id INTEGER NOT NULL,

            name TEXT NOT NULL,

            category TEXT,

            location TEXT,

            activity_date TEXT,

            cost REAL DEFAULT 0,

            description TEXT,

            FOREIGN KEY (trip_id)
                REFERENCES trips(id)
                ON DELETE CASCADE

        )
    """)


    # =====================================================
    # COMMUNITY POSTS
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS community_posts (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            title TEXT NOT NULL,

            content TEXT NOT NULL,

            destination TEXT,

            category TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE

        )
    """)


    # =====================================================
    # CITIES
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS cities (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            country TEXT NOT NULL,

            description TEXT,

            best_time TEXT,

            average_budget REAL DEFAULT 0,

            popular_activities TEXT

        )
    """)


    # =====================================================
    # CALENDAR EVENTS
    # =====================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS calendar_events (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            trip_id INTEGER,

            title TEXT NOT NULL,

            event_date TEXT NOT NULL,

            description TEXT,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (trip_id)
                REFERENCES trips(id)
                ON DELETE CASCADE

        )
    """)


    # =====================================================
    # DEFAULT CITIES
    # =====================================================

    city_count = connection.execute(
        "SELECT COUNT(*) FROM cities"
    ).fetchone()[0]


    if city_count == 0:

        cities = [

            (
                "Paris",
                "France",
                "The city of lights, famous for the Eiffel Tower, museums and beautiful streets.",
                "April to June",
                150000,
                "Eiffel Tower, Louvre Museum, Seine River Cruise"
            ),

            (
                "New York",
                "USA",
                "A vibrant city known for Times Square, Central Park and the Statue of Liberty.",
                "April to June",
                180000,
                "Times Square, Central Park, Statue of Liberty"
            ),

            (
                "Tokyo",
                "Japan",
                "A modern Japanese city combining technology, culture, food and tradition.",
                "March to May",
                170000,
                "Tokyo Tower, Shibuya, Senso-ji Temple"
            ),

            (
                "Dubai",
                "UAE",
                "A modern destination famous for luxury shopping, architecture and desert experiences.",
                "November to March",
                140000,
                "Burj Khalifa, Desert Safari, Dubai Mall"
            ),

            (
                "London",
                "United Kingdom",
                "A historic city with famous landmarks, museums and royal attractions.",
                "May to September",
                160000,
                "Big Ben, London Eye, Buckingham Palace"
            ),

            (
                "Singapore",
                "Singapore",
                "A clean and modern city known for gardens, attractions and amazing food.",
                "February to April",
                130000,
                "Gardens by the Bay, Marina Bay Sands, Sentosa"
            )

        ]


        connection.executemany("""
            INSERT INTO cities (
                name,
                country,
                description,
                best_time,
                average_budget,
                popular_activities
            )

            VALUES (?, ?, ?, ?, ?, ?)
        """, cities)


    # =====================================================
    # SAVE CHANGES
    # =====================================================

    connection.commit()

    connection.close()