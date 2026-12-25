import sqlite3
import os

# Get the project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database file path
DATABASE_PATH = os.path.join(BASE_DIR, "database", "promptai.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection
def initialize_database():
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prompt_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_type TEXT NOT NULL,
            user_input TEXT,
            generated_prompt TEXT NOT NULL,
            category TEXT,
            prompt_length TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()
def save_prompt(
    input_type,
    user_input,
    generated_prompt,
    category,
    prompt_length
):
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO prompt_history (
            input_type,
            user_input,
            generated_prompt,
            category,
            prompt_length
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        input_type,
        user_input,
        generated_prompt,
        category,
        prompt_length
    ))

    connection.commit()
    connection.close()