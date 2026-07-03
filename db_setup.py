import sqlite3

# Adatbázis fájl létrehozása (vagy csatlakozás, ha már létezik)
conn = sqlite3.connect('smarthome.db')
cursor = conn.cursor()

# Tábla létrehozása a hőmérő adatainak
cursor.execute('''
    CREATE TABLE IF NOT EXISTS sensor_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_name TEXT,
        temperature REAL,
        humidity INTEGER,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')

# Tábla létrehozása az okoskonnektorok/kapcsolók állapotának
cursor.execute('''
    CREATE TABLE IF NOT EXISTS device_status (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_name TEXT,
        is_on BOOLEAN,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')

conn.commit()
conn.close()

print("Az SQLite adatbázis (smarthome.db) és a táblák sikeresen létrejöttek!")