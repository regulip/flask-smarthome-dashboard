import os
import sqlite3
from dotenv import load_dotenv
from tuya_connector import TuyaOpenAPI

# 1. Beállítások és azonosítók betöltése
load_dotenv()
ACCESS_ID = os.getenv("TUYA_API_KEY")
ACCESS_KEY = os.getenv("TUYA_API_SECRET")
DEVICE_ID = os.getenv("TUYA_THERMOMETER_ID")

API_ENDPOINT = "https://openapi.tuyaeu.com"

# 2. Tuya kapcsolat felépítése
openapi = TuyaOpenAPI(API_ENDPOINT, ACCESS_ID, ACCESS_KEY)
openapi.connect()

print("Adatok lekérése a felhőből...")
response = openapi.get(f"/v1.0/iot-03/devices/{DEVICE_ID}/status")

if response.get('success'):
    status_data = response.get('result')

    # Változók előkészítése
    temp = 0.0
    humidity = 0

    # A Tuya listaként adja vissza az értékeket, ezen megyünk végig
    for item in status_data:
        if item['code'] == 'va_temperature':
            # Elosztjuk 10-zel a pontos tizedes értékhez
            temp = item['value'] / 10.0
        elif item['code'] == 'va_humidity':
            humidity = item['value']

    print(f"Mért értékek: Hőmérséklet: {temp}°C, Páratartalom: {humidity}%")

    # 3. Adatok mentése az adatbázisba
    conn = sqlite3.connect('smarthome.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO sensor_data (device_name, temperature, humidity)
        VALUES (?, ?, ?)
    ''', ('Nappali Hőmérő', temp, humidity))

    conn.commit()
    conn.close()

    print("Siker! Az adatok mentésre kerültek a smarthome.db adatbázisba.")
else:
    print("Hiba az adatok lekérésekor:")
    print(response)