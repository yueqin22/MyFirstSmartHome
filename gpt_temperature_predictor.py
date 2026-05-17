import requests
import json
from datetime import datetime, timedelta
import time
import paho.mqtt.client as mqtt
import numpy as np
from typing import List, Dict
from openai import OpenAI

# Configuration
API_URL = "http://localhost:5000/api"
PREDICTION_TOPIC = "aircon/prediction/gpt"
MQTT_BROKER = "localhost"
MQTT_PORT = 1883

# OpenAI Configuration
client = OpenAI(
    base_url="https://api.gptapi.us/v1",
    api_key="sk-Ewv4n5AcG7qB66nmBeCd23516bBe40839d87A03b6c5368Ac"
)


class GPTTemperaturePredictor:
    def __init__(self):
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.setup_mqtt()
        self.historical_data = []
        self.last_prediction = None

    def setup_mqtt(self):
        try:
            self.client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.client.loop_start()
            print("Connected to MQTT broker")
        except Exception as e:
            print(f"Failed to connect to MQTT broker: {e}")

    def on_connect(self, client, userdata, flags, rc):
        print(f"Connected with result code {rc}")

    def get_historical_data(self) -> List[Dict]:
        """Get historical temperature data"""
        try:
            print("Fetching historical temperature data...")
            response = requests.get(f"{API_URL}/temperature/history")
            if response.status_code == 200:
                data = response.json()
                print(f"Successfully fetched {len(data)} historical data points")
                if len(data) > 0:
                    print(f"Latest temperature: {data[-1]['value']}°C at {data[-1]['timestamp']}")
                return data
            print(f"Failed to fetch historical data. Status code: {response.status_code}")
            return []
        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return []

    def analyze_temperature_trend(self, data: List[Dict]) -> Dict:
        """Analyze temperature trend"""
        if not data:
            print("No data available for trend analysis")
            return {"trend": "stable", "change_rate": 0}

        values = [item['value'] for item in data]
        timestamps = [datetime.fromisoformat(item['timestamp']) for item in data]

        # Calculate temperature change rate
        if len(values) > 1:
            change_rate = (values[-1] - values[0]) / len(values)
            print(f"Temperature change rate: {change_rate:.2f}°C per interval")
        else:
            change_rate = 0
            print("Insufficient data points for change rate calculation")

        # Determine trend
        if abs(change_rate) < 0.1:
            trend = "stable"
        elif change_rate > 0:
            trend = "increasing"
        else:
            trend = "decreasing"

        print(f"Detected trend: {trend}")

        return {
            "trend": trend,
            "change_rate": change_rate,
            "current_temp": values[-1],
            "avg_temp": sum(values) / len(values)
        }

    def prepare_gpt_prompt(self, historical_data: List[Dict], trend_analysis: Dict) -> str:
        """Prepare GPT prompt"""
        # Prepare recent data
        recent_data = historical_data[-10:]  # Use last 10 data points
        data_str = "\n".join([
            f"Time: {item['timestamp']}, Temperature: {item['value']}°C"
            for item in recent_data
        ])

        current_time = datetime.now()
        next_15min = current_time + timedelta(minutes=15)
        next_30min = current_time + timedelta(minutes=30)
        next_60min = current_time + timedelta(minutes=60)

        return f"""As an AI temperature prediction expert, analyze the following temperature data and predict future trends:

Historical Data:
{data_str}

Current Analysis:
- Current Temperature: {trend_analysis['current_temp']}°C
- Average Temperature: {trend_analysis['avg_temp']:.1f}°C
- Current Trend: {trend_analysis['trend']}
- Change Rate: {trend_analysis['change_rate']:.2f}°C per interval
- Current Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}

Please provide a detailed temperature prediction for the following time periods:
1. Next 15 minutes (until {next_15min.strftime('%H:%M:%S')})
2. Next 30 minutes (until {next_30min.strftime('%H:%M:%S')})
3. Next 60 minutes (until {next_60min.strftime('%H:%M:%S')})

Consider:
1. Current temperature trend and rate of change
2. Time of day and typical temperature patterns
3. Historical temperature variations
4. Potential environmental factors

Format your response as follows:
- Next 15 minutes: [prediction with confidence level]
- Next 30 minutes: [prediction with confidence level]
- Next 60 minutes: [prediction with confidence level]
- Trend Analysis: [brief explanation of the trend]
- Confidence Level: [high/medium/low]
- Reasoning: [detailed explanation of your prediction]"""

    def get_gpt_prediction(self, prompt: str) -> str:
        """Get GPT prediction result"""
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system",
                     "content": "You are a professional temperature prediction expert. Please provide accurate predictions based on the provided data."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error getting GPT prediction: {e}")
            return "Error in prediction service"

    def publish_prediction(self, prediction: str, trend_analysis: Dict):
        """Publish prediction to MQTT"""
        try:
            current_time = datetime.now()
            payload = {
                "prediction": prediction,
                "trend_analysis": trend_analysis,
                "timestamp": current_time.isoformat(),
                "prediction_time": {
                    "current": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "next_15min": (current_time + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
                    "next_30min": (current_time + timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S"),
                    "next_60min": (current_time + timedelta(minutes=60)).strftime("%Y-%m-%d %H:%M:%S")
                }
            }

            # Only print time and prediction result
            print(f"\n[{current_time.strftime('%Y-%m-%d %H:%M:%S')}]")
            print("Prediction:")
            print(prediction)
            print("\nWaiting for next prediction... (15 minutes)")

            self.client.publish(PREDICTION_TOPIC, json.dumps(payload))
        except Exception as e:
            print(f"Error publishing prediction: {e}")

    def run(self):
        """Run prediction service"""
        print("Temperature Prediction Service Started...")
        while True:
            try:
                # Get historical data
                historical_data = self.get_historical_data()
                if not historical_data:
                    time.sleep(60)
                    continue

                # Analyze temperature trend
                trend_analysis = self.analyze_temperature_trend(historical_data)

                # Prepare GPT prompt
                prompt = self.prepare_gpt_prompt(historical_data, trend_analysis)

                # Get GPT prediction
                prediction = self.get_gpt_prediction(prompt)

                if prediction == "Error in prediction service":
                    time.sleep(60)
                    continue

                # Publish prediction result
                self.publish_prediction(prediction, trend_analysis)

                # Wait for 15 minutes
                time.sleep(900)

            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)


if __name__ == "__main__":
    predictor = GPTTemperaturePredictor()
    try:
        predictor.run()
    except KeyboardInterrupt:
        print("\nService Stopped")