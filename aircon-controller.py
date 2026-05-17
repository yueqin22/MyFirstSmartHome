import paho.mqtt.client as mqtt
import json
import time
import requests

# MQTT 配置
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
CONTROL_TOPIC = "aircon/control"
STATUS_TOPIC = "aircon/status"
STATE_TOPIC = "aircon/state"
API_URL = "http://localhost:5000/api/states/aircon"

class AirConditionerController:
    def __init__(self):
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.load_state()
        self.last_update = time.time()
        self.update_interval = 5  # 每5秒更新一次状态

    def load_state(self):
        try:
            response = requests.get("http://localhost:5000/api/states")
            self.state = response.json()["aircon"]
            print("Loaded initial state:", self.state)
        except:
            self.state = {
                "power": False,
                "temperature": 25,
                "fan_speed": "medium",
                "fan_direction": "auto",
                "mode": "cool"
            }
            print("Using default state:", self.state)

    def on_connect(self, client, userdata, flags, rc):
        print(f"Connected with result code {rc}")
        self.client.subscribe(CONTROL_TOPIC)
        # 连接后立即发布一次状态
        self.publish_status()

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            print(f"Received command: {payload}")

            # 更新状态
            if "power" in payload:
                self.state["power"] = payload["power"]
            if "temperature" in payload:
                self.state["temperature"] = payload["temperature"]
            if "fan_speed" in payload:
                self.state["fan_speed"] = payload["fan_speed"]
            if "fan_direction" in payload:
                self.state["fan_direction"] = payload["fan_direction"]
            if "mode" in payload:
                self.state["mode"] = payload["mode"]

            # 保存到API
            try:
                requests.post(API_URL, json=self.state)
                print("State saved to API")
            except Exception as e:
                print(f"Failed to update state: {e}")

            # 发布状态到MQTT
            self.publish_status()

        except Exception as e:
            print(f"Error processing message: {e}")

    def publish_status(self):
        """发布状态到MQTT"""
        try:
            # 更新状态时间戳
            self.state["last_update"] = time.time()
            
            # 发布到两个主题
            self.client.publish(STATUS_TOPIC, json.dumps(self.state))
            self.client.publish(STATE_TOPIC, json.dumps({
                "power": self.state["power"],
                "mode": self.state["mode"],
                "temperature": self.state["temperature"],
                "timestamp": self.state["last_update"]
            }))
            print(f"Published status: {self.state}")
        except Exception as e:
            print(f"Error publishing status: {e}")

    def update_status_periodically(self):
        """定期更新状态"""
        while True:
            try:
                current_time = time.time()
                if current_time - self.last_update >= self.update_interval:
                    self.publish_status()
                    self.last_update = current_time
                time.sleep(1)
            except Exception as e:
                print(f"Error in status update loop: {e}")
                time.sleep(1)

    def start(self):
        try:
            print("Connecting to MQTT broker...")
            self.client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.client.loop_start()
            
            # 启动定期状态更新
            self.update_status_periodically()
            
        except KeyboardInterrupt:
            print("\nShutting down controller...")
            self.client.loop_stop()
            self.client.disconnect()
        except Exception as e:
            print(f"Error in controller: {e}")
            self.client.loop_stop()
            self.client.disconnect()

if __name__ == "__main__":
    controller = AirConditionerController()
    try:
        controller.start()
    except KeyboardInterrupt:
        print("\nController stopped by user")
        