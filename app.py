import os
import requests
import sqlite3
import threading
import time
from flask import Flask, render_template, redirect, url_for, jsonify
from dotenv import load_dotenv
from tuya_connector import TuyaOpenAPI

#BEÁLLÍTÁSOK ÉS HITELÉSÍTÉS
load_dotenv()

# Govee
GOVEE_API_KEY = os.getenv("GOVEE_API_KEY")
GOVEE_DEVICE_MAC = os.getenv("GOVEE_DEVICE_MAC")
GOVEE_DEVICE_MODEL = os.getenv("GOVEE_DEVICE_MODEL")

# Tuya
TUYA_API_KEY = os.getenv("TUYA_API_KEY")
TUYA_API_SECRET = os.getenv("TUYA_API_SECRET")
TUYA_ENDPOINT = "https://openapi.tuyaeu.com"

openapi = TuyaOpenAPI(TUYA_ENDPOINT, TUYA_API_KEY, TUYA_API_SECRET)
openapi.connect()

app = Flask(__name__)


# HÁTTÉRBEN FUTÓ ADATGYŰJTŐ AUTOMATIKA
def background_logger():
    # Késleltetés
    time.sleep(3)
    print("\n[AUTOMATIKA] Háttérben futó adatgyűjtés elindult!")

    while True:
        try:
            thermometer_id = os.getenv("TUYA_THERMOMETER_ID")
            if thermometer_id:
                response = openapi.get(f"/v1.0/iot-03/devices/{thermometer_id}/status")

                if response.get('success'):
                    status_data = response.get('result')
                    temp = 0.0
                    humidity = 0

                    for item in status_data:
                        if item['code'] == 'va_temperature':
                            temp = item['value'] / 10.0
                        elif item['code'] == 'va_humidity':
                            humidity = item['value']

                    # Mentés az adatbázisba
                    conn = sqlite3.connect('smarthome.db')
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO sensor_data (device_name, temperature, humidity)
                        VALUES (?, ?, ?)
                    ''', ('Nappali Hőmérő', temp, humidity))
                    conn.commit()
                    conn.close()

                    print(f"[AUTOMATIKA] Sikeres mentés az adatbázisba: {temp}°C, {humidity}%")
        except Exception as e:
            print(f"[AUTOMATIKA] Hiba történt: {e}")

        # Várakozás a következő mérésig (ásodperc)
        time.sleep(60)


# Automatika elindítása (daemon=True: ha a szerver leáll, ez is leáll)
threading.Thread(target=background_logger, daemon=True).start()


# Eszközök aktuális állapotának lekérdezése
@app.route('/api/device-status')
def get_device_status():
    # Alapértelmezésben mindent kikapcsoltnak veszünk
    status_data = {"govee": False, "bulb1": False, "bulb2": False, "switch": False}

    # Tuya eszközök lekérdezése
    device_map = {
        'bulb1': os.getenv("TUYA_BULB_1_ID"),
        'bulb2': os.getenv("TUYA_BULB_2_ID"),
        'switch': os.getenv("TUYA_SWITCH_ID")
    }

    for name, dev_id in device_map.items():
        if dev_id:
            try:
                resp = openapi.get(f"/v1.0/iot-03/devices/{dev_id}/status")
                if resp.get('success'):
                    for item in resp.get('result', []):
                        # A lámpáknál switch_led, a kapcsolónál switch_1 lehet a kód
                        if item['code'] in ['switch_led', 'switch_1']:
                            status_data[name] = item['value']
            except Exception as e:
                print(f"Hiba {name} állapotának lekérdezésekor: {e}")

    # Govee lekérdezése
    try:
        url = f"https://developer-api.govee.com/v1/devices/state?device={GOVEE_DEVICE_MAC}&model={GOVEE_DEVICE_MODEL}"
        headers = {"Govee-API-Key": GOVEE_API_KEY}
        resp = requests.get(url, headers=headers).json()
        if resp.get('data') and resp['data'].get('properties'):
            for prop in resp['data']['properties']:
                if 'powerState' in prop:
                    status_data['govee'] = (prop['powerState'] == 'on')
    except Exception as e:
        print(f"Hiba Govee állapotának lekérdezésekor: {e}")

    return jsonify(status_data)

# WEBSZERVER ÉS ÚTVONALAK

@app.route('/')
def index():
    conn = sqlite3.connect('smarthome.db')
    cursor = conn.cursor()
    cursor.execute("SELECT temperature, humidity, timestamp FROM sensor_data ORDER BY id DESC LIMIT 1")
    latest_data = cursor.fetchone()
    conn.close()

    if latest_data:
        temp, humidity, timestamp = latest_data
    else:
        temp, humidity, timestamp = ("Nincs", "Nincs", "Nincs")

    return render_template('index.html', temp=temp, humidity=humidity, time=timestamp)


@app.route('/govee/<action>', methods=['POST'])
def control_govee(action):
    url = "https://developer-api.govee.com/v1/devices/control"
    headers = {"Govee-API-Key": GOVEE_API_KEY, "Content-Type": "application/json"}
    payload = {
        "device": GOVEE_DEVICE_MAC,
        "model": GOVEE_DEVICE_MODEL,
        "cmd": {"name": "turn", "value": action}
    }
    requests.put(url, headers=headers, json=payload)
    return jsonify({"status": "success", "device": "govee", "action": action})


# Módosított Tuya vezérlés
@app.route('/tuya/<device_name>/<action>', methods=['POST'])
def control_tuya(device_name, action):
    device_map = {
        'bulb1': os.getenv("TUYA_BULB_1_ID"),
        'bulb2': os.getenv("TUYA_BULB_2_ID"),
        'switch': os.getenv("TUYA_SWITCH_ID")
    }

    device_id = device_map.get(device_name)

    if device_id:
        is_on = True if action == 'on' else False
        command_code = 'switch_led' if 'bulb' in device_name else 'switch_1'

        commands = {'commands': [{'code': command_code, 'value': is_on}]}
        openapi.post(f'/v1.0/iot-03/devices/{device_id}/commands', commands)

    return jsonify({"status": "success", "device": device_name, "action": action})

# Nyers adat lekérése a JavaScript-nek
@app.route('/api/latest-data')
def get_latest_data():
    conn = sqlite3.connect('smarthome.db')
    cursor = conn.cursor()
    cursor.execute("SELECT temperature, humidity, timestamp FROM sensor_data ORDER BY id DESC LIMIT 1")
    latest_data = cursor.fetchone()
    conn.close()

    if latest_data:
        # JSON formátum
        return jsonify({
            'temp': latest_data[0],
            'humidity': latest_data[1],
            'time': latest_data[2]
        })
    else:
        return jsonify({'temp': 'Nincs', 'humidity': 'Nincs', 'time': 'Nincs'})


# Adatok a grafikonhoz (utolsó 20 mérés)
@app.route('/api/chart-data')
def get_chart_data():
    conn = sqlite3.connect('smarthome.db')
    cursor = conn.cursor()

    # Lekérjük az utolsó 20 sort, majd megfordítjuk (ORDER BY id ASC), az időrend miatt
    cursor.execute('''
        SELECT temperature, timestamp 
        FROM (SELECT * FROM sensor_data ORDER BY id DESC LIMIT 20) 
        ORDER BY id ASC
    ''')
    data = cursor.fetchall()
    conn.close()

    labels = []
    temps = []

    for row in data:
        time_only = row[1][11:16]
        labels.append(time_only)
        temps.append(row[0])

    return jsonify({'labels': labels, 'temps': temps})

if __name__ == '__main__':
    # A host='0.0.0.0' engedélyezi, hogy a hálózat többi gépe is lássa a szervert
    app.run(host='0.0.0.0', debug=True, port=5000, use_reloader=False)