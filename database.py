import sqlite3
import re

# Path to the SQLite database file
DB_PATH = 'soundwave.db'

def create_connection():
    '''
    Create and return a new database connection.
    :return: sqlite3.Connection
    '''
    conn = sqlite3.connect(DB_PATH)
    # simple REGEXP helper used by some CHECKs/triggers if needed
    conn.create_function('REGEXP', 2, lambda pattern, value: 1 if value and re.search(pattern, value) else 0)
    return conn


def execute_query(query, params=()):
    '''
    Execute a query with optional parameters.
    :param query: query string
    :param params: tuple of parameters
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute(query, params)
    conn.commit()
    conn.close()


def fetch_query(query, params=()):
    '''
    Fetch rows from a query with optional parameters.
    :param query: query string
    :param params: tuple of parameters
    :return: list of rows
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return rows


# --- Create tables ---
def create_all_tables():
    '''
    Create all necessary tables in the database.
    :return: None
    '''

    # create connection
    conn = create_connection()
    c = conn.cursor()

    # cities
    c.execute('''
    CREATE TABLE IF NOT EXISTS cities (
        city_id INTEGER PRIMARY KEY,
        city_name TEXT,
        population INTEGER
    )
    ''')

    # music types
    c.execute('''
    CREATE TABLE IF NOT EXISTS music_type (
        music_type_id INTEGER PRIMARY KEY,
        music_type_name TEXT
    )
    ''')

    # event locations
    c.execute('''
    CREATE TABLE IF NOT EXISTS event_location (
        event_location_id INTEGER PRIMARY KEY,
        event_location_name TEXT
    )
    ''')

    # event types
    c.execute('''
    CREATE TABLE IF NOT EXISTS event_type (
        event_type_id INTEGER PRIMARY KEY,
        event_type_name TEXT
    )
    ''')

    # bands
    c.execute('''
    CREATE TABLE IF NOT EXISTS bands (
        band_id INTEGER PRIMARY KEY,
        band_name TEXT,
        date_established TEXT,
        number_of_members INTEGER,
        city_id INTEGER,
        music_type_id INTEGER,
        is_complete INTEGER DEFAULT 0,
        contact_email TEXT,
        contact_phone TEXT,
        website TEXT,
        instagram TEXT,
        FOREIGN KEY (city_id) REFERENCES cities(city_id),
        FOREIGN KEY (music_type_id) REFERENCES music_type(music_type_id)
    )
    ''')

    # musicians
    c.execute('''
    CREATE TABLE IF NOT EXISTS musicians (
        musician_id INTEGER PRIMARY KEY,
        musician_name TEXT,
        musician_last_name TEXT,
        musician_age INTEGER,
        is_band_manager INTEGER DEFAULT 0,
        band_id INTEGER,
        FOREIGN KEY (band_id) REFERENCES bands(band_id)
    )
    ''')

    # skills (master)
    c.execute('''
    CREATE TABLE IF NOT EXISTS skills (
        skill_id INTEGER PRIMARY KEY,
        skill_name TEXT UNIQUE
    )
    ''')

    # musician_skills join table
    c.execute('''
    CREATE TABLE IF NOT EXISTS musician_skills (
        musician_id INTEGER,
        skill_id INTEGER,
        PRIMARY KEY (musician_id, skill_id),
        FOREIGN KEY (musician_id) REFERENCES musicians(musician_id),
        FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
    )
    ''')

    # events (named events in app)
    c.execute('''
    CREATE TABLE IF NOT EXISTS events (
        event_id INTEGER PRIMARY KEY,
        event_name TEXT,
        event_date TEXT,
        event_location_id INTEGER,
        event_type_id INTEGER,
        FOREIGN KEY (event_location_id) REFERENCES event_location(event_location_id),
        FOREIGN KEY (event_type_id) REFERENCES event_type(event_type_id)
    )
    ''')

    # performances (plural) expected by the app
    c.execute('''
    CREATE TABLE IF NOT EXISTS performances (
        performance_id INTEGER PRIMARY KEY,
        band_id INTEGER,
        event_id INTEGER,
        rating REAL,
        revenue REAL,
        attendance INTEGER,
        FOREIGN KEY (band_id) REFERENCES bands(band_id),
        FOREIGN KEY (event_id) REFERENCES events(event_id)
    )
    ''')

    conn.commit()
    conn.close()


# --- simple insert queries used by the app to insert mock data ---
def insert_cities_table_data():
    '''
    Insert mock data into the cities table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO cities (city_id, city_name, population) VALUES
    (1, 'Belfast', 1000000),
    (2, 'London', 12000000),
    (4, 'Liverpool', 3000000),
    (5, 'St Albans', 100000),
    (6, 'Bristol', 2000000);
    ''')
    conn.commit()
    conn.close()


def insert_music_types_table_data():
    '''
    Insert mock data into the music_type table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO music_type (music_type_id, music_type_name) VALUES
    (1, 'Rock'),
    (2, 'Pop'),
    (3, 'Country'),
    (4, 'Heavy Metal');
    ''')
    conn.commit()
    conn.close()


def insert_event_location_table_data():
    '''
    Insert mock data into the event_location table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO event_location (event_location_id, event_location_name) VALUES
    (1, 'Hyde Park'),
    (2, 'Heaton Park'),
    (3, 'Victoria Square'),
    (4, 'Princes Street Gardens'),
    (5, 'O2 Arena'),
    (6, 'PinkPop'),
    (7, 'Asia'),
    (8, 'Australia'),
    (9, 'South America'),
    (10, 'Canada'),
    (11, 'Sweden'),
    (12, 'Mexico'),
    (13, 'Brisbane'),
    (14, 'Sydney'),
    (15, 'Germany'),
    (16, 'Czech Republic'),
    (17, 'Spain'),
    (18, 'Serbia'),
    (19, 'Portugal');
    ''')
    conn.commit()
    conn.close()


def insert_event_type_table_data():
    '''
    Insert mock data into the event_type table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO event_type (event_type_id, event_type_name) VALUES
    (1, 'Private gig'),
    (2, 'Festival'),
    (3, 'Concert'),
    (4, 'Charity Event'),
    (5, 'TV Show'),
    (6, 'Tour'),
    (7, 'Fest');
    ''')
    conn.commit()
    conn.close()


def insert_bands_table_data():
    '''
    Insert mock data into the bands table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO bands 
    (band_id, band_name, date_established, number_of_members, city_id, music_type_id, is_complete, contact_email, contact_phone, website, instagram)
     VALUES
    (1, 'The Beatles', '1960-09-18T00:00:00', 4, 1, 1, 1, 'beatles@gmail.com', '+440895674512', 'TheBeatles.com#http://TheBeatles.com#', 'TheBeatlesInsta#http://TheBeatlesInsta#'),
    (2, 'Kiss', '1973-09-16T00:00:00', 4, 2, 1, 1, 'kiss@gmail.com', '+449057483998', 'Kiss.com#http://Kiss.com#', 'KissInsta#http://KissInsta#'),
    (3, 'Iron Maiden', '1975-12-10T00:00:00', 6, 2, 1, 1, 'IronMaiden@gmail.com', '+448576890496', 'IronMaiden.com#http://IronMaiden.com#', 'IronMaidenInsta#http://IronMaidenInsta#'),
    (4, 'Sabaton', '1999-10-09T00:00:00', 5, 6, 1, 0, 'Sabaton@gmail.com', '+449475657574', 'Sabaton.com#http://Sabaton.com#', 'SabatonInsta#http://SabatonInsta#'),
    (5, 'The HU', '2016-08-20T00:00:00', 4, 5, 1, 0, 'TheHU@gmail.com', '+443948484848', 'TheHU.com#http://TheHU.com#', 'TheHUInsta#http://TheHUInsta#');
    ''')
    conn.commit()
    conn.close()


def insert_musicians_table_data():
    '''
    Insert mock data into the musicians table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO musicians (musician_id, musician_name, musician_last_name, musician_age, is_band_manager, band_id) VALUES
    (17, 'Paul', 'Stanley', 73, 1, 2),
    (18, 'Gene', 'Simmons', 76, 0, 2),
    (19, 'Ace', 'Frehley', 74, 0, 2),
    (20, 'Peter', 'Criss', 79, 0, 2),
    (21, 'Steve', 'Harris', 69, 1, 3),
    (22, 'Bruce', 'Dickinson', 67, 0, 3),
    (23, 'Dave', 'Murray', 68, 0, 3),
    (24, 'Adrian', 'Smith', 68, 0, 3),
    (25, 'Nicko', 'McBrain', 71, 0, 3),
    (26, 'Janick', 'Gers', 68, 0, 3),
    (27, 'Joakim', 'Brodén', 45, 1, 4),
    (28, 'Pär', 'Sundström', 44, 0, 4),
    (29, 'Chris', 'Rörland', 38, 0, 4),
    (30, 'Hannes', 'Van Dahl', 35, 0, 4),
    (31, 'Tommy', 'Johansson', 37, 0, 4),
    (32, 'Galbadrakh', 'Tsendbaatar', 35, 1, 5),
    (33, 'Nyamjantsan', 'Galsanjamts', 43, 0, 5),
    (34, 'Enkhsaikhan', 'Batjargal', 35, 0, 5),
    (35, 'Temuulen', 'Naranbaatar', 35, 0, 5),
    (3, 'John', 'Lennon', 40, 1, 1),
    (4, 'Paul', 'McCartney', 83, 0, 1),
    (5, 'George', 'Harrison', 58, 0, 1),
    (6, 'Ringo', 'Starr', 85, 1, 1);
    ''')
    conn.commit()
    conn.close()


def insert_musical_skills_table_data():
    '''
    Insert mock data into the skills table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO skills (skill_id, skill_name) VALUES
    (1, 'Guitar'),
    (2, 'Singing'),
    (3, 'Drums'),
    (4, 'Bass Guitar'),
    (5, 'Keyboard');
    ''')
    conn.commit()
    conn.close()


def insert_musician_musical_skills_table_data():
    '''
    Insert mock data into the musician_skills join table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO musician_skills (musician_id, skill_id) VALUES
    (3, 1),
    (3, 2),
    (4, 4),
    (5, 4),
    (6, 5),
    (6, 2),
    (17, 1),
    (18, 5),
    (19, 2),
    (20, 5),
    (21, 4),
    (22, 3),
    (23, 3),
    (24, 5),
    (25, 2),
    (26, 1),
    (27, 3),
    (28, 4),
    (29, 1),
    (30, 4),
    (30, 3),
    (31, 1),
    (31, 2),
    (32, 5),
    (32, 4),
    (33, 3),
    (33, 4),
    (34, 4),
    (34, 2),
    (35, 5),
    (35, 1),
    (3, 3);
    ''')
    conn.commit()
    conn.close()


def insert_music_events_table_data():
    '''
    Insert mock data into the events table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO events (event_id, event_name, event_date, event_location_id, event_type_id) VALUES
    (1, 'All Rock Stars', '2025-10-31T00:00:00', 1, 2),
    (2, 'Sweden Rock Festival', '2025-03-25T00:00:00', 2, 2),
    (3, 'The Metal Fest', '2025-01-20T00:00:00', 11, 2),
    (4, 'Australia & New Zealand Tour', '2025-10-02T00:00:00', 13, 6),
    (5, 'Australia & New Zealand Tour', '2025-11-03T00:00:00', 14, 6),
    (6, 'Tallink Silja Baltic Queen', '2025-12-04T00:00:00', 11, 6),
    (7, 'Wacken Open Air', '2013-05-25T00:00:00', 5, 6),
    (8, 'The Great Show', '2025-05-16T00:00:00', 16, 5),
    (9, 'Exit Festival', '2025-02-06T00:00:00', 18, 2),
    (10, 'Pilsen, Liberation Festival', '2025-07-30T00:00:00', 16, 2);
    ''')

    conn.commit()
    conn.close()


def insert_performances_table_data():
    '''
    Insert mock data into the performances table.
    :return: None
    '''
    conn = create_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO performances (performance_id, band_id, event_id, rating, revenue, attendance) VALUES
    (1, 1, 1, 10, 3700, 10000),
    (2, 1, 3, 4, 4800, 25000),
    (3, 2, 1, 6, 5900, 95000),
    (4, 2, 2, 6, 2700, 32000),
    (5, 2, 3, 4, 1500, 45000),
    (6, 3, 4, 5, 2400, 20000),
    (7, 3, 5, 10, 1200, 30000),
    (8, 3, 6, 4, 7500, 40000),
    (9, 3, 2, 10, 10200, 50000),
    (10, 3, 3, 9, 11200, 60000),
    (11, 3, 4, 7, 6300, 70000),
    (12, 4, 5, 2, 2700, 80000),
    (13, 4, 6, 1, 5850, 90000),
    (14, 4, 2, 10, 4970, 100000),
    (15, 4, 1, 4, 9120, 110000),
    (16, 5, 3, 7, 7370, 120000),
    (17, 5, 4, 3, 5400, 130000),
    (18, 5, 5, 4, 12540, 140000),
    (19, 5, 6, 8, 13200, 150000);
    ''')
    conn.commit()
    conn.close()


def drop_all_tables():
    '''
    Drop all tables in the database.
    :return: list of dropped table names
    '''

    conn = create_connection()
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    rows = c.fetchall()
    names = [r[0] for r in rows]
    for n in names:
        c.execute(f'DROP TABLE IF EXISTS "{n}"')
    conn.commit()
    conn.close()
    return names


