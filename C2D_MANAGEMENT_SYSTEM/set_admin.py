from Database.database import connect_db, create_settings_tables, hash_password

USERNAME = "Sneha"
PASSWORD = "Sneha123"

create_settings_tables()
salt, password_hash = hash_password(PASSWORD)

conn = connect_db()
cursor = conn.cursor()
cursor.execute("DELETE FROM admin")
cursor.execute(
    "INSERT INTO admin (username, password_hash, salt) VALUES (?, ?, ?)",
    (USERNAME, password_hash, salt)
)
conn.commit()
conn.close()

print(f"Admin account set ho gaya: {USERNAME}")
