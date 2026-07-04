import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), 'mafia.db')

def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if tables do not exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Matches table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            match_id INTEGER PRIMARY KEY AUTOINCREMENT,
            winner TEXT,
            rounds INTEGER,
            duration INTEGER
        )
    ''')
    
    # Players table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER,
            name TEXT,
            role TEXT,
            strategy TEXT,
            status TEXT,
            FOREIGN KEY(match_id) REFERENCES matches(match_id)
        )
    ''')
    
    # Voting history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voting (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id INTEGER,
            round INTEGER,
            voter TEXT,
            target TEXT,
            FOREIGN KEY(match_id) REFERENCES matches(match_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def log_match(winner, rounds, duration):
    """Logs a completed match and returns its match_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO matches (winner, rounds, duration) VALUES (?, ?, ?)",
        (winner, rounds, duration)
    )
    match_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return match_id

def log_players(match_id, players_list):
    """
    Logs players of a match.
    players_list is a list of dicts: [{'name': ..., 'role': ..., 'strategy': ..., 'status': ...}]
    """
    conn = get_connection()
    cursor = conn.cursor()
    for p in players_list:
        cursor.execute(
            "INSERT INTO players (match_id, name, role, strategy, status) VALUES (?, ?, ?, ?, ?)",
            (match_id, p['name'], p['role'], p['strategy'], p['status'])
        )
    conn.commit()
    conn.close()

def log_vote(match_id, round_num, voter, target):
    """Logs a vote cast in a match round."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO voting (match_id, round, voter, target) VALUES (?, ?, ?, ?)",
        (match_id, round_num, voter, target)
    )
    conn.commit()
    conn.close()

# Initialize DB on load
init_db()
