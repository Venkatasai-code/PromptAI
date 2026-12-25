from database.db import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT * FROM prompt_history
    ORDER BY id DESC
    LIMIT 1
""")

record = cursor.fetchone()

print(dict(record) if record else "No records found!")

connection.close()