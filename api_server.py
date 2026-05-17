from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 配置文件路径
STATE_FILE = "device_states.json"
TEMPERATURE_FILE = "temperature_data.txt"

# 默认状态
DEFAULT_STATES = {
    "lights": {
        "1": False,
        "2": False,
        "3": False,
        "4": False,
        "5": False,
        "mode": "custom"
    },
    "lock": {
        "locked": False
    },
    "curtain": {
        "position": 0,
        "status": "paused"
    },
    "aircon": {
        "power": "off",
        "mode": "auto",
        "temperature": 25,
        "fan_speed": "medium",
        "fan_direction": "auto"
    }
}


def load_states():
    if not os.path.exists(STATE_FILE):
        return DEFAULT_STATES
    try:
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    except:
        return DEFAULT_STATES


def save_states(states):
    with open(STATE_FILE, 'w') as f:
        json.dump(states, f, indent=2)


def store_temperature(temperature, timestamp):
    try:
        with open(TEMPERATURE_FILE, 'a') as f:
            f.write(json.dumps({
                "value": temperature,
                "timestamp": timestamp
            }) + "\n")
    except Exception as e:
        print(f"Error storing temperature: {e}")


@app.route('/api/states', methods=['GET'])
def get_states():
    return jsonify(load_states())


@app.route('/api/states/lights', methods=['POST'])
def update_lights():
    states = load_states()
    data = request.json
    states['lights'] = {**states['lights'], **data}
    save_states(states)
    return jsonify({"success": True})


@app.route('/api/states/lock', methods=['POST'])
def update_lock():
    states = load_states()
    data = request.json
    states['lock'] = {**states['lock'], **data}
    save_states(states)
    return jsonify({"success": True})


@app.route('/api/states/curtain', methods=['POST'])
def update_curtain():
    states = load_states()
    data = request.json
    states['curtain'] = {**states['curtain'], **data}
    save_states(states)
    return jsonify({"success": True})


@app.route('/api/states/aircon', methods=['POST'])
def update_aircon():
    states = load_states()
    data = request.json
    states['aircon'] = {**states['aircon'], **data}
    save_states(states)
    return jsonify({"success": True})


@app.route('/api/temperature/history', methods=['GET'])
def get_temperature_history():
    try:
        if not os.path.exists(TEMPERATURE_FILE):
            return jsonify([])

        with open(TEMPERATURE_FILE, 'r') as f:
            lines = f.readlines()

        # 只返回最近100条记录
        data = [json.loads(line) for line in lines[-100:]]
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/temperature', methods=['POST'])
def receive_temperature():
    data = request.json
    store_temperature(data['value'], data['timestamp'])
    return jsonify({"success": True})


if __name__ == '__main__':
    app.run(debug=True, port=5000)

    