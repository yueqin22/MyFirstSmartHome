"""
室内温度监测服务 - Indoor Temperature Monitoring Service
提供温度数据的采集、存储、统计和预测功能
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
import sqlite3
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Tuple
import statistics
from collections import deque
import threading
import time

app = Flask(__name__)
CORS(app)

# 数据库配置
DB_FILE = "temperature.db"
JSON_DIR = "temperature_data"  # JSON数据存储目录
MAX_HISTORY_DAYS = 30  # 保留30天历史数据

# 确保JSON目录存在
if not os.path.exists(JSON_DIR):
    os.makedirs(JSON_DIR)

@dataclass
class TemperatureReading:
    """温度读数数据类"""
    value: float
    timestamp: datetime
    sensor_id: str = "default"
    location: str = "indoor"
    humidity: Optional[float] = None

@dataclass
class TemperatureStats:
    """温度统计数据类"""
    current: float
    average: float
    min: float
    max: float
    trend: str  # 'rising', 'falling', 'stable'
    change_rate: float  # 变化率 (°C/hour)
    count: int

class TemperatureDatabase:
    """温度数据库管理类"""

    def __init__(self, db_file: str = DB_FILE):
        self.db_file = db_file
        self._init_db()

    def _init_db(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_file) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS temperature_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    value REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    sensor_id TEXT DEFAULT 'default',
                    location TEXT DEFAULT 'indoor',
                    humidity REAL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON temperature_readings(timestamp)
            """)
            conn.commit()

    def add_reading(self, reading: TemperatureReading) -> bool:
        """添加温度读数"""
        try:
            with sqlite3.connect(self.db_file) as conn:
                conn.execute(
                    """INSERT INTO temperature_readings 
                       (value, timestamp, sensor_id, location, humidity)
                       VALUES (?, ?, ?, ?, ?)""",
                    (reading.value, reading.timestamp, reading.sensor_id,
                     reading.location, reading.humidity)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding reading: {e}")
            return False

    def get_recent_readings(self, hours: int = 24, limit: int = 1000) -> List[Dict]:
        """获取最近N小时的温度读数"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        with sqlite3.connect(self.db_file) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                """SELECT * FROM temperature_readings 
                   WHERE timestamp > ? 
                   ORDER BY timestamp DESC 
                   LIMIT ?""",
                (cutoff_time, limit)
            )
            rows = cursor.fetchall()
            return [dict(row) for row in reversed(rows)]

    def get_stats(self, hours: int = 1) -> Optional[TemperatureStats]:
        """获取指定时间段的统计信息"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.execute(
                """SELECT value, timestamp FROM temperature_readings 
                   WHERE timestamp > ? 
                   ORDER BY timestamp""",
                (cutoff_time,)
            )
            rows = cursor.fetchall()

            if not rows:
                return None

            values = [row[0] for row in rows]
            timestamps = [datetime.fromisoformat(row[1]) for row in rows]

            # 计算趋势
            if len(values) >= 2:
                first_half = values[:len(values)//2]
                second_half = values[len(values)//2:]
                avg_first = statistics.mean(first_half)
                avg_second = statistics.mean(second_half)

                if avg_second > avg_first + 0.5:
                    trend = "rising"
                elif avg_second < avg_first - 0.5:
                    trend = "falling"
                else:
                    trend = "stable"

                # 计算变化率 (°C/hour)
                time_diff = (timestamps[-1] - timestamps[0]).total_seconds() / 3600
                if time_diff > 0:
                    change_rate = (values[-1] - values[0]) / time_diff
                else:
                    change_rate = 0
            else:
                trend = "stable"
                change_rate = 0

            return TemperatureStats(
                current=values[-1],
                average=round(statistics.mean(values), 2),
                min=round(min(values), 2),
                max=round(max(values), 2),
                trend=trend,
                change_rate=round(change_rate, 3),
                count=len(values)
            )

    def cleanup_old_data(self):
        """清理过期数据"""
        cutoff_time = datetime.now() - timedelta(days=MAX_HISTORY_DAYS)
        with sqlite3.connect(self.db_file) as conn:
            conn.execute(
                "DELETE FROM temperature_readings WHERE timestamp < ?",
                (cutoff_time,)
            )
            conn.commit()

class TemperatureMonitor:
    """温度监控器 - 单例模式"""
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.db = TemperatureDatabase()
        self._latest_reading: Optional[TemperatureReading] = None
        self._callbacks: List[callable] = []
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def add_reading(self, value: float, sensor_id: str = "default",
                    location: str = "indoor", humidity: Optional[float] = None) -> bool:
        """添加新的温度读数"""
        reading = TemperatureReading(
            value=value,
            timestamp=datetime.now(),
            sensor_id=sensor_id,
            location=location,
            humidity=humidity
        )

        if self.db.add_reading(reading):
            self._latest_reading = reading
            # 触发回调
            for callback in self._callbacks:
                try:
                    callback(reading)
                except Exception as e:
                    print(f"Callback error: {e}")
            return True
        return False

    def get_latest(self) -> Optional[TemperatureReading]:
        """获取最新读数"""
        return self._latest_reading

    def get_history(self, hours: int = 24) -> List[Dict]:
        """获取历史数据"""
        return self.db.get_recent_readings(hours=hours)

    def get_statistics(self, hours: int = 1) -> Optional[Dict]:
        """获取统计数据"""
        stats = self.db.get_stats(hours=hours)
        if stats:
            return asdict(stats)
        return None

    def register_callback(self, callback: callable):
        """注册数据更新回调"""
        self._callbacks.append(callback)

    def unregister_callback(self, callback: callable):
        """注销回调"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)

# 全局温度监控器实例
monitor = TemperatureMonitor()

# ==================== API 路由 ====================

@app.route('/api/temperature', methods=['POST'])
def receive_temperature():
    """接收新的温度读数"""
    data = request.json
    try:
        value = float(data['value'])
        sensor_id = data.get('sensor_id', 'default')
        location = data.get('location', 'indoor')
        humidity = data.get('humidity')

        if monitor.add_reading(value, sensor_id, location, humidity):
            return jsonify({
                "success": True,
                "message": "Temperature reading recorded",
                "data": {
                    "value": value,
                    "timestamp": datetime.now().isoformat()
                }
            })
        else:
            return jsonify({"success": False, "error": "Failed to save reading"}), 500

    except (KeyError, ValueError, TypeError) as e:
        return jsonify({"success": False, "error": f"Invalid data: {str(e)}"}), 400

@app.route('/api/temperature/current', methods=['GET'])
def get_current_temperature():
    """获取当前温度"""
    latest = monitor.get_latest()
    if latest:
        return jsonify({
            "value": latest.value,
            "timestamp": latest.timestamp.isoformat(),
            "sensor_id": latest.sensor_id,
            "location": latest.location,
            "humidity": latest.humidity
        })
    return jsonify({"error": "No temperature data available"}), 404

@app.route('/api/temperature/history', methods=['GET'])
def get_temperature_history():
    """获取温度历史数据"""
    hours = request.args.get('hours', 24, type=int)
    data = monitor.get_history(hours=hours)

    # 格式化响应
    formatted_data = [{
        "value": row['value'],
        "timestamp": row['timestamp'],
        "sensor_id": row['sensor_id'],
        "location": row['location'],
        "humidity": row['humidity']
    } for row in data]

    return jsonify(formatted_data)

@app.route('/api/temperature/stats', methods=['GET'])
def get_temperature_stats():
    """获取温度统计信息"""
    hours = request.args.get('hours', 1, type=int)
    stats = monitor.get_statistics(hours=hours)

    if stats:
        return jsonify(stats)
    return jsonify({"error": "No data available for statistics"}), 404

@app.route('/api/temperature/summary', methods=['GET'])
def get_temperature_summary():
    """获取温度数据摘要（用于仪表盘）"""
    # 从JSON文件加载当天温度数据
    temperature_data = generate_today_temperature_data()
    
    # 获取当前时间
    now = datetime.now()
    current_hour = now.hour
    
    # 找到当前时间对应的温度数据
    current_data = None
    for item in temperature_data:
        item_time = datetime.fromisoformat(item['timestamp'])
        if item_time.hour == current_hour:
            current_data = item
            break
    
    # 如果没有找到当前小时的数据，使用最后一个数据点
    if not current_data and temperature_data:
        current_data = temperature_data[-1]
    
    # 计算统计信息
    values = [item['value'] for item in temperature_data]
    if values:
        stats_24h = {
            "current": current_data['value'] if current_data else values[-1],
            "average": round(statistics.mean(values), 2),
            "min": round(min(values), 2),
            "max": round(max(values), 2),
            "count": len(values)
        }
        
        # 计算趋势和变化率
        if len(values) >= 2:
            first_half = values[:len(values)//2]
            second_half = values[len(values)//2:]
            avg_first = statistics.mean(first_half)
            avg_second = statistics.mean(second_half)
            
            if avg_second > avg_first + 0.5:
                stats_24h["trend"] = "rising"
            elif avg_second < avg_first - 0.5:
                stats_24h["trend"] = "falling"
            else:
                stats_24h["trend"] = "stable"
            
            # 计算变化率 (°C/hour)
            time_diff = 24  # 24小时
            change_rate = (values[-1] - values[0]) / time_diff
            stats_24h["change_rate"] = round(change_rate, 3)
        else:
            stats_24h["trend"] = "stable"
            stats_24h["change_rate"] = 0
    else:
        stats_24h = None
    
    # 为了保持兼容性，返回与原来相同的格式
    return jsonify({
        "current": current_data,
        "stats_1h": None,  # 不再计算1小时统计
        "stats_24h": stats_24h,
        "history": temperature_data,
        "data_points": len(temperature_data)
    })

@app.route('/api/temperature/cleanup', methods=['POST'])
def cleanup_temperature_data():
    """手动触发数据清理"""
    monitor.db.cleanup_old_data()
    return jsonify({"success": True, "message": "Old data cleaned up"})

def get_today_json_file():
    """获取当天的JSON文件路径"""
    today = datetime.now().strftime('%Y-%m-%d')
    return os.path.join(JSON_DIR, f'temperature_{today}.json')

def generate_today_temperature_data():
    """生成当天24小时的温度数据并保存到JSON文件"""
    today = datetime.now()
    today_date = today.strftime('%Y-%m-%d')
    json_file = get_today_json_file()
    
    # 检查JSON文件是否已存在
    if os.path.exists(json_file):
        # 文件已存在，返回已有的数据
        with open(json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    # 生成当天24小时的数据
    temperature_data = []
    base_temp = 22.0  # 基础温度
    
    for hour in range(24):
        # 模拟温度变化：使用正弦波 + 随机噪声
        # 一天内的温度变化模式：早晨低，中午高，晚上降低
        if 6 <= hour < 12:
            # 早晨温度上升
            temp_variation = 2 + 3 * (hour - 6) / 6
        elif 12 <= hour < 18:
            # 中午到傍晚温度较高
            temp_variation = 5 - (hour - 12) / 6
        else:
            # 晚上到凌晨温度较低
            if hour < 6:
                temp_variation = 2 - hour / 6
            else:
                temp_variation = 2
        
        # 生成随机噪声（-1.0 到 1.0）
        random_noise = (hash(f'{today_date}_{hour}') % 100 - 50) / 50
        temperature = base_temp + temp_variation + random_noise
        humidity = 45 + temp_variation + random_noise * 5
        
        # 生成时间戳
        timestamp = datetime(today.year, today.month, today.day, hour, 0, 0)
        
        # 添加到数据列表
        temperature_data.append({
            "timestamp": timestamp.isoformat(),
            "value": round(temperature, 1),
            "sensor_id": "living_room",
            "location": "indoor",
            "humidity": round(humidity, 1)
        })
    
    # 保存到JSON文件
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(temperature_data, f, ensure_ascii=False, indent=2)
    
    return temperature_data

@app.route('/api/temperature/generate-mock', methods=['POST'])
def generate_mock_data():
    """生成模拟历史温度数据（当天24小时，每小时一个点，只生成缺失的数据）"""
    try:
        # 生成当天温度数据
        temperature_data = generate_today_temperature_data()
        
        # 将数据保存到数据库
        readings_count = 0
        for item in temperature_data:
            timestamp = datetime.fromisoformat(item['timestamp'])
            reading = TemperatureReading(
                value=item['value'],
                timestamp=timestamp,
                sensor_id=item['sensor_id'],
                location=item['location'],
                humidity=item['humidity']
            )
            if monitor.db.add_reading(reading):
                readings_count += 1
                # 更新监控器的最新读数
                monitor._latest_reading = reading
        
        return jsonify({
            "success": True,
            "message": f"Generated {readings_count} temperature readings for today",
            "data_points": len(temperature_data),
            "hours": 24,
            "interval_minutes": 60
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    print("Starting Temperature Monitoring Service...")
    print(f"Database: {DB_FILE}")
    app.run(debug=True, port=5001)
