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

    <!-- 温度图表 -->
    <div class="chart-section">
      <div class="chart-header">
        <h3>24-Hour Temperature History</h3>
      </div>
      <div class="chart-container">
        <canvas ref="chartCanvas"></canvas>
      </div>
      <div class="chart-footer">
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
import Chart from 'chart.js/auto';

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
const chartInstance = ref(null);
const chartCanvas = ref(null);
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
    const response = await axios.post(`${API_BASE_URL}/api/temperature/generate-mock`, {
      hours: 24,
      interval: 10
    });
    console.log('Mock data generated:', response.data);
    return response.data.success;
  } catch (error) {
    console.error('Failed to generate mock data:', error);
    return false;
  }
};

const fetchTemperatureData = async () => {
  try {
    // 每次刷新都检查并生成过去24小时的温度数据（只生成缺失的小时）
    console.log('Checking and generating temperature data for the past 24 hours...');
    await generateMockData();
    
    // 获取摘要数据（包含当前温度、统计信息和历史数据）
    const response = await axios.get(`${API_BASE_URL}/api/temperature/summary`);
    const data = response.data;

    if (data.current) {
      currentTemp.value = data.current.value;
      lastUpdateTime.value = new Date(data.current.timestamp)
        .toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // 使用 stats_24h 或 stats_1h，如果都没有则使用当前温度作为默认值
    const statsData = data.stats_24h || data.stats_1h;
    if (statsData) {
      stats.value = {
        average: statsData.average?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        min: statsData.min?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        max: statsData.max?.toFixed(1) || data.current?.value?.toFixed(1) || '--',
        trend: statsData.trend || 'stable',
        change_rate: statsData.change_rate?.toFixed(2) || 0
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
      // 确保不会因为数据更新导致无限递归
      if (JSON.stringify(historyData.value) !== JSON.stringify(data.history)) {
        historyData.value = data.history;
      }
    }
  } catch (error) {
    console.error('Failed to fetch temperature data:', error);
  }
};



const createChart = () => {
  if (!chartCanvas.value) return;

  const ctx = chartCanvas.value.getContext('2d');

  // 创建渐变色
  const gradient = ctx.createLinearGradient(0, 0, 0, 300);
  gradient.addColorStop(0, 'rgba(75, 192, 192, 0.4)');
  gradient.addColorStop(1, 'rgba(75, 192, 192, 0.05)');

  chartInstance.value = new Chart(ctx, {
    type: 'line',
    data: {
      labels: [],
      datasets: [{
        label: 'Temperature (°C)',
        data: [],
        borderColor: '#4BC0C0',
        backgroundColor: gradient,
        borderWidth: 3,
        tension: 0.4,
        fill: true,
        pointBackgroundColor: '#4BC0C0',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      plugins: {
        legend: {
          display: false
        },
        tooltip: {
          backgroundColor: 'rgba(0, 0, 0, 0.8)',
          titleFont: { size: 14, weight: 'bold' },
          bodyFont: { size: 13 },
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            label: (context) => {
              return ` Temperature: ${context.parsed.y.toFixed(1)}°C`;
            }
          }
        }
      },
      scales: {
        y: {
          min: 15,
          max: 35,
          ticks: {
            stepSize: 2,
            callback: (value) => `${value}°C`,
            font: { size: 11 }
          },
          grid: {
            color: 'rgba(0, 0, 0, 0.05)',
            drawBorder: false
          }
        },
        x: {
          ticks: {
            maxRotation: 0,
            autoSkip: true,
            maxTicksLimit: 8,
            font: { size: 11 }
          },
          grid: {
            display: false
          }
        }
      }
    }
  });
};

const updateChart = () => {
  if (!chartInstance.value || !historyData.value || historyData.value.length === 0) return;

  try {
    const labels = historyData.value.map(item => {
      const date = new Date(item.timestamp);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    });

    const values = historyData.value.map(item => item.value);

    chartInstance.value.data.labels = labels;
    chartInstance.value.data.datasets[0].data = values;
    chartInstance.value.update('none');
  } catch (error) {
    console.error('Chart update error:', error);
  }
};

// ==================== 生命周期 ====================
onMounted(() => {
  createChart();
  fetchTemperatureData();
  updateTimer.value = setInterval(fetchTemperatureData, UPDATE_INTERVAL);
});

onUnmounted(() => {
  if (updateTimer.value) {
    clearInterval(updateTimer.value);
  }
  if (chartInstance.value) {
    chartInstance.value.destroy();
  }
});

// 监听数据变化自动更新图表
watch(historyData, () => {
  if (historyData.value.length > 0) {
    updateChart();
  }
}, { deep: true });
</script>

<style scoped>
.temperature-monitor {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 16px;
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
  font-size: 3rem;
  font-weight: 700;
  line-height: 1;
}

.temp-unit {
  font-size: 1.5rem;
  font-weight: 400;
  color: #6c757d;
}

.temp-status {
  font-size: 0.9rem;
  color: #6c757d;
  margin-top: 4px;
}

.temp-normal { color: #28a745; }
.temp-cold { color: #17a2b8; }
.temp-hot { color: #dc3545; }

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  padding: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  text-align: center;
}

.stat-label {
  font-size: 0.85rem;
  color: #6c757d;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2c3e50;
}

.trend-rising { color: #dc3545; }
.trend-falling { color: #17a2b8; }
.trend-stable { color: #6c757d; }

.trend-arrow {
  margin-right: 4px;
}

.chart-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.chart-header h3 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

.time-range-selector {
  display: flex;
  gap: 8px;
}

.range-btn {
  padding: 6px 16px;
  border: 1px solid #dee2e6;
  background: white;
  border-radius: 20px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s;
}

.range-btn:hover {
  background: #f8f9fa;
}

.range-btn.active {
  background: #4BC0C0;
  color: white;
  border-color: #4BC0C0;
}

.chart-container {
  height: 300px;
  position: relative;
}

.chart-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  font-size: 0.85rem;
  color: #6c757d;
}

.temp-alert {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  border-radius: 12px;
  margin-top: 20px;
}

.alert-cold {
  background: #e3f2fd;
  border: 1px solid #90caf9;
}

.alert-hot {
  background: #ffebee;
  border: 1px solid #ef9a9a;
}

.alert-icon {
  font-size: 2rem;
}

.alert-title {
  font-weight: 600;
  margin-bottom: 4px;
}

.alert-message {
  font-size: 0.9rem;
  color: #6c757d;
}

@media (max-width: 768px) {
  .monitor-header {
    flex-direction: column;
    text-align: center;
  }

  .current-temp-display {
    text-align: center;
  }

  .temp-value {
    font-size: 2.5rem;
  }

  .chart-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .chart-container {
    height: 250px;
  }
}
</style>
