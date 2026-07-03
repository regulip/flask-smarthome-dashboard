# Smart Home Vezérlőpult (Flask & Python)

Egy full-stack, helyi hálózaton futó okosotthon vezérlőpult, amely Python és Flask alapokon épült. A projekt több IoT hardverplatformot (Tuya, Govee) integrál egyetlen, aszinkron webes felületre.

## Funkciók és Jellemzők

* Egységes hardvervezérlés: Tuya (SmartLife) okosizzók, kapcsolók és Govee LED szalagok kezelése egy letisztult felületről.
* Valós idejű állapot-szinkronizáció: A vezérlőpult betöltéskor aszinkron módon lekérdezi az eszközök fizikai állapotát a felhőből, így a felület mindig a valós állapotot tükrözi.
* Automatizált adatgyűjtés: Egy háttérben futó Python szál (threading) folyamatosan lekérdezi a hőmérséklet és páratartalom adatokat egy Tuya okosszenzorból, majd azokat egy helyi adatbázisban tárolja.
* Interaktív adatvizualizáció: A visszamenőleges klímaadatok valós időben jelennek meg egy Chart.js grafikonon, anélkül, hogy a weboldalt frissíteni kellene.
* Aszinkron felhasználói felület: Minden parancs és adatlekérés AJAX/Fetch API-n keresztül történik a megszakításmentes működés érdekében.

## Használt Technológiák

* Backend: Python 3, Flask, Threading, SQLite3
* Frontend: HTML5, CSS3, JavaScript (Fetch API), Chart.js
* Hardver integrációk: 
  * `tuya-connector-python` (Tuya Cloud API)
  * `requests` (Govee Developer API)

## Telepítés és Beállítás

### 1. A repository klónozása
```bash
git clone [https://github.com/regulip/flask-smarthome-dashboard.git](https://github.com/FELHASZNALONEVED/flask-smarthome-dashboard.git)
cd flask-smarthome-dashboard
```

## Képernyőkép

<img width="890" height="559" alt="1" src="https://github.com/user-attachments/assets/d38a5450-2e26-491c-8f4f-fb089cbf8729" />
<img width="872" height="582" alt="2" src="https://github.com/user-attachments/assets/04778b31-5778-4786-b674-daf8320f9ba3" />

