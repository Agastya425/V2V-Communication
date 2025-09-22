from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import threading
import time
import random

app = Flask(__name__)
socketio = SocketIO(app)

# Vehicles data
vehicles = [
    {"id": "you", "type": "car", "lat": 16.5830, "lon": 82.0058, "history": [], "speed": 0},
    {"id": "v1", "type": "car", "lat": 16.5832, "lon": 82.0060, "history": [], "speed": 0},
    {"id": "v2", "type": "bus", "lat": 16.5834, "lon": 82.0063, "history": [], "speed": 0},
    {"id": "v3", "type": "ambulance", "lat": 16.5837, "lon": 82.0066, "history": [], "speed": 0},
    {"id": "v4", "type": "bike", "lat": 16.5829, "lon": 82.0060, "history": [], "speed": 0},
]

DSRC_RANGE = 300       # meters
DSRC_LATENCY = 1.5     # seconds
G5_RANGE = 1000        # meters
G5_LATENCY = 3         # seconds

current_mode = "DSRC"  # default

def move_vehicles():
    while True:
        latency = DSRC_LATENCY if current_mode=="DSRC" else G5_LATENCY
        for v in vehicles:
            v["history"].append((v["lat"], v["lon"]))
            if len(v["history"])>5:
                v["history"].pop(0)
            delta_lat = (random.random()-0.5) * 0.00006
            delta_lon = (random.random()-0.5) * 0.00006
            v["lat"] += delta_lat
            v["lon"] += delta_lon
            v["speed"] = random.randint(20,50)
        socketio.emit('update', {"vehicles": vehicles, "mode": current_mode})
        time.sleep(latency)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/toggle_mode/<mode>')
def toggle_mode(mode):
    global current_mode
    if mode.upper() in ["DSRC", "5G"]:
        current_mode = mode.upper()
    return f"Mode switched to {current_mode}"

if __name__ == "__main__":
    thread = threading.Thread(target=move_vehicles)
    thread.daemon = True
    thread.start()
    socketio.run(app, debug=True)
