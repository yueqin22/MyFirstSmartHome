<template>
  <div class="temperature-monitor">
    <!-- 标题和当前温度 -->
    <div class="monitor-header">
      <h2 class="monitor-title">
        <i class="temperature-icon">🌡️</i>
        Indoor Temperature Monitoring
      </h2>
      <div class="current-temp-display">
        <div class="temp-value" :class="tempStatusClass">
          {{ currentTempDisplay }}
          <span class="temp-unit">°C</span>
        </div>
        <div class="temp-status">{{ tempStatusText }}</div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">24h Average</div>
        <div class="stat-value">{{ stats.average }}°C</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Min / Max</div>
        <div class="stat-value">{{ stats.min }}°C / {{ stats.max }}°C</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Trend</div>
        <div class="stat-value" :class="trendClass">
          <span class="trend-arrow">{{ trendArrow }}</span>
          {{ stats.trend }}
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Change Rate</div>
        <div class="stat-value">{{ stats.change_rate }}°C/h</div>
      </div>
    </div>

    <!-- 24小时温度列表 -->
    <div class="temperature-list-section">
      <div class="list-header">
        <h3>24-Hour Temperature History</h3>
      </div>
      <div class="temperature-list">
        <div class="temperature-header">
          <div class="time">Time</div>
          <div class="temp">Temperature</div>
          <div class="humidity">Humidity</div>
        </div>
        <div 
          v-for="item in historyData" 
          :key="item.timestamp" 
          class="temperature-item"
          :class="getTemperatureClass(item.value)"
        >
          <div class="time">{{ formatTime(item.timestamp) }}</div>
          <div class="temp">{{ item.value }}°C</div>
          <div class="humidity">{{ item.humidity }}%</div>
        </div>
      </div>
      <div class="list-footer">
        <span class="update-time">Last updated: {{ lastUpdateTime }}</span>
        <span class="data-points">{{ historyData.length }} data points</span>
      </div>
    </div>

    <!-- 温度预警 -->
    <div v-if="showAlert" class="temp-alert" :class="alertType">
      <div class="alert-icon">⚠️</div>
      <div class="alert-content">
        <div class="alert-title">{{ alertTitle }}</div>
        <div class="alert-message">{{ alertMessage }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import axios from 'axios';

// ==================== 配置 ====================
const API_BASE_URL = 'http://localhost:5001';
const UPDATE_INTERVAL = 10000; // 10秒更新一次

// ==================== 响应式数据 ====================
const currentTemp = ref(null);
const historyData = ref([]);
const stats = ref({
  average: '--',
  min: '--',
  max: '--',
  trend: 'stable',
  change_rate: 0
});
const lastUpdateTime = ref('--:--');
const updateTimer = ref(null);

// 温度预警阈值
const TEMP_THRESHOLDS = {
  tooCold: 16,
  cold: 18,
  hot: 26,
  tooHot: 28
};

// ==================== 计算属性 ====================
const currentTempDisplay = computed(() => {
  return currentTemp.value !== null ? currentTemp.value.toFixed(1) : '--';
});

const tempStatusClass = computed(() => {
  if (currentTemp.value === null) return '';
  if (currentTemp.value < TEMP_THRESHOLDS.cold) return 'temp-cold';
  if (currentTemp.value > TEMP_THRESHOLDS.hot) return 'temp-hot';
  return 'temp-normal';
});

const tempStatusText = computed(() => {
  if (currentTemp.value === null) return 'No data';
  if (currentTemp.value < TEMP_THRESHOLDS.tooCold) return 'Too Cold!';
  if (currentTemp.value < TEMP_THRESHOLDS.cold) return 'Cold';
  if (currentTemp.value > TEMP_THRESHOLDS.tooHot) return 'Too Hot!';
  if (currentTemp.value > TEMP_THRESHOLDS.hot) return 'Hot';
  return 'Comfortable';
});

const trendClass = computed(() => {
  const trend = stats.value.trend;
  if (trend === 'rising') return 'trend-rising';
  if (trend === 'falling') return 'trend-falling';
  return 'trend-stable';
});

const trendArrow = computed(() => {
  const trend = stats.value.trend;
  if (trend === 'rising') return '↑';
  if (trend === 'falling') return '↓';
  return '→';
});

const showAlert = computed(() => {
  if (currentTemp.value === null) return false;
  return currentTemp.value < TEMP_THRESHOLDS.tooCold ||
         currentTemp.value > TEMP_THRESHOLDS.tooHot;
});

const alertType = computed(() => {
  if (currentTemp.value === null) return '';
  return currentTemp.value < TEMP_THRESHOLDS.tooCold ? 'alert-cold' : 'alert-hot';
});

const alertTitle = computed(() => {
  if (currentTemp.value === null) return '';
  return currentTemp.value < TEMP_THRESHOLDS.tooCold
    ? 'Temperature Too Low!'
    : 'Temperature Too High!';
});

const alertMessage = computed(() => {
  if (currentTemp.value === null) return '';
  return currentTemp.value < TEMP_THRESHOLDS.tooCold
    ? `Current temperature (${currentTemp.value.toFixed(1)}°C) is below comfortable range. Consider turning on the heater.`
    : `Current temperature (${currentTemp.value.toFixed(1)}°C) is above comfortable range. Consider turning on the air conditioner.`;
});

// ==================== 方法 ====================
const generateMockData = async () => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/temperature/generate-mock`);
    console.log('Mock data generated:', response.data);
    return response.data.success;
  } catch (error) {
    console.error('Failed to generate mock data:', error);
    return false;
  }
};

// 添加一个标志来防止并发请求
let isFetchingData = false;

const fetchTemperatureData = async () => {
  // 防止并发请求
  if (isFetchingData) return;
  
  try {
    isFetchingData = true;
    console.log('Fetching temperature data...');
    
    // 每次刷新都检查并生成当天的温度数据（如果不存在）
    await generateMockData();
    
    // 获取摘要数据（包含当前温度、统计信息和历史数据）
    const response = await axios.get(`${API_BASE_URL}/api/temperature/summary`);
    const data = response.data;
    
    console.log('API Response:', data);

    if (data.current) {
      currentTemp.value = data.current.value;
      lastUpdateTime.value = new Date(data.current.timestamp)
        .toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // 使用 stats_24h
    if (data.stats_24h) {
      stats.value = {
        average: data.stats_24h.average?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        min: data.stats_24h.min?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        max: data.stats_24h.max?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        trend: data.stats_24h.trend || 'stable',
        change_rate: data.stats_24h.change_rate?.toFixed(2) || 0
      };
    } else if (data.current) {
      // 只有当前温度，没有统计数据时
      stats.value = {
        average: data.current.value.toFixed(1),
        min: data.current.value.toFixed(1),
        max: data.current.value.toFixed(1),
        trend: 'stable',
        change_rate: 0
      };
    }

    if (data.history && data.history.length > 0) {
        // 按时间排序
        const sortedData = [...data.history].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
        
        // 只有当数据真正变化时才更新
        const oldDataStr = JSON.stringify(historyData.value);
        const newDataStr = JSON.stringify(sortedData);
        
        if (oldDataStr !== newDataStr) {
          console.log('Data changed, updating history');
          historyData.value = sortedData;
        } else {
          console.log('Data unchanged, skipping update');
        }
      }
  } catch (error) {
    console.error('Failed to fetch temperature data:', error);
  } finally {
    isFetchingData = false;
  }
};

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

// 获取温度对应的CSS类
const getTemperatureClass = (value) => {
  if (value < TEMP_THRESHOLDS.cold) return 'temp-cold';
  if (value > TEMP_THRESHOLDS.hot) return 'temp-hot';
  return 'temp-normal';
};

// ==================== 生命周期 ====================
onMounted(() => {
  console.log('TemperatureMonitor mounted');
  fetchTemperatureData();
  updateTimer.value = setInterval(fetchTemperatureData, UPDATE_INTERVAL);
});

onUnmounted(() => {
  if (updateTimer.value) {
    clearInterval(updateTimer.value);
  }
});

// 移除watch监听器，避免无限递归
</script>

<style scoped>
.temperature-monitor {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 16px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  max-width: 1000px;
  margin: 0 auto;
}

.monitor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.monitor-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.temperature-icon {
  font-size: 1.8rem;
}

.current-temp-display {
  text-align: right;
}

.temp-value {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0;
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.temp-unit {
  font-size: 1.2rem;
  font-weight: 400;
}

.temp-status {
  font-size: 0.9rem;
  color: #6c757d;
  margin-top: 4px;
}

.temp-cold {
  color: #3498db;
}

.temp-normal {
  color: #27ae60;
}

.temp-hot {
  color: #e74c3c;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  padding: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
  text-align: center;
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.12);
}

.stat-label {
  font-size: 0.8rem;
  color: #6c757d;
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

.trend-rising {
  color: #e74c3c;
}

.trend-falling {
  color: #3498db;
}

.trend-stable {
  color: #27ae60;
}

.trend-arrow {
  margin-right: 4px;
}

.temperature-list-section {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
  margin-bottom: 24px;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.list-header h3 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

.temperature-list {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 16px;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.temperature-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background-color: #f8f9fa;
  border-bottom: 2px solid #e9ecef;
  font-weight: 600;
  color: #2c3e50;
}

.temperature-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #f8f9fa;
  transition: background-color 0.2s ease;
}

.temperature-item:hover {
  background-color: #f8f9fa;
}

.temperature-item:last-child {
  border-bottom: none;
}

.temperature-item .time {
  font-size: 0.9rem;
  color: #6c757d;
  width: 80px;
}

.temperature-item .temp {
  font-size: 1.1rem;
  font-weight: 600;
  flex: 1;
  text-align: center;
}

.temperature-item .humidity {
  font-size: 0.9rem;
  color: #6c757d;
  width: 80px;
  text-align: right;
}

.temperature-item.temp-cold .temp {
  color: #3498db;
}

.temperature-item.temp-normal .temp {
  color: #27ae60;
}

.temperature-item.temp-hot .temp {
  color: #e74c3c;
}

.list-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85rem;
  color: #6c757d;
  padding-top: 16px;
  border-top: 1px solid #e9ecef;
}

.temp-alert {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-top: 20px;
}

.alert-cold {
  background: #d1ecf1;
  border-color: #bee5eb;
}

.alert-hot {
  background: #f8d7da;
  border-color: #f5c6cb;
}

.alert-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
  margin-top: 2px;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-weight: 600;
  margin-bottom: 4px;
  color: #856404;
}

.alert-cold .alert-title {
  color: #0c5460;
}

.alert-hot .alert-title {
  color: #721c24;
}

.alert-message {
  font-size: 0.9rem;
  color: #856404;
  margin: 0;
}

.alert-cold .alert-message {
  color: #0c5460;
}

.alert-hot .alert-message {
  color: #721c24;
}

@media (max-width: 768px) {
  .monitor-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .current-temp-display {
    align-self: flex-end;
  }
  
  .stats-grid {
    grid-template-columns: 1fr 1fr;
  }
  
  .temperature-list {
    max-height: 300px;
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .temp-value {
    font-size: 2rem;
  }
  
  .temperature-list {
    max-height: 250px;
  }
  
  .temperature-item {
    padding: 10px 12px;
  }
  
  .temperature-item .time,
  .temperature-item .humidity {
    width: 70px;
    font-size: 0.8rem;
  }
  
  .temperature-item .temp {
    font-size: 1rem;
  }
}
</style>