<template>
  <!-- 左侧导航栏 -->
  <div class="sidebar">
    <nav class="sidebar-nav">
      <ul class="nav-list">
        <li class="nav-item">
          <a href="#welcome" class="nav-link" @click.prevent="scrollToSection('welcome')">
            <span>👋</span>
            <span>Welcome</span>
          </a>
        </li>
        <li class="nav-item">
          <a href="#temperature" class="nav-link" @click.prevent="scrollToSection('temperature')">
            <span>🌡️</span>
            <span>Indoor Temperature Monitoring</span>
          </a>
        </li>
        <li class="nav-item">
          <a href="#ai-assistant" class="nav-link" @click.prevent="scrollToSection('ai-assistant')">
            <span>🤖</span>
            <span>DeepSeek AI Assistant</span>
          </a>
        </li>
        <li class="nav-item">
          <a href="#device-control" class="nav-link" @click.prevent="scrollToSection('device-control')">
            <span>🏠</span>
            <span>Device Control</span>
          </a>
        </li>
      </ul>
    </nav>
  </div>

  <!-- 主内容区域 -->
  <div class="main-content">
    <div class="content-wrapper">
      <header id="welcome" class="text-center welcome-header">
          <div>
            <h1 class="mt-3">Welcome to the Smart Home Control System</h1>
            <p class="lead">Effortlessly manage your home's environment from one place.</p>
            <p class="display-4">{{ currentDate }}</p>
          </div>
        </header>

        <!-- 室内温度监测组件 -->
        <section id="temperature" class="section-container">
          <div class="section-card">
            <div class="section-header">
              <h3 class="section-title">
                <span class="section-icon">🌡️</span>
                Indoor Temperature Monitoring
              </h3>
            </div>
            <div class="section-body">
              <TemperatureMonitor />
            </div>
          </div>
        </section>

        <!-- DeepSeek AI Assistant Module -->
        <section id="ai-assistant" class="section-container">
          <div class="section-card">
            <div class="section-header">
              <h3 class="section-title">
                <span class="section-icon">🤖</span>
                DeepSeek AI Assistant
              </h3>
            </div>
            <div class="section-body">
              <p>Connect with DeepSeek AI to get temperature predictions and smart home recommendations.</p>

              <div class="mb-3">
                <textarea
                  v-model="aiInput"
                  class="form-control"
                  placeholder="Ask DeepSeek about temperature trends or get smart home suggestions..."
                  rows="3"
                ></textarea>
              </div>

              <div class="text-end">
                <button class="btn btn-success" @click="askAI" :disabled="isAsking">
                  {{ isAsking ? 'Processing...' : 'Ask DeepSeek' }}
                </button>
              </div>

              <div class="mt-4" v-if="aiResponse">
                <h6 class="ai-response-title">DeepSeek Response:</h6>
                <div class="ai-response-content" v-html="aiResponse"></div>
              </div>
              <div class="mt-4" v-if="aiError">
                <h6>Error:</h6>
                <div class="alert alert-danger">{{ aiError }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- 设备控制卡片 - 整合为一个独立模块 -->
        <section id="device-control" class="section-container">
          <div class="section-card">
            <div class="section-header device-control-header">
              <h3 class="section-title device-control-title">
                <span class="section-icon">🏠</span>
                Device Control
              </h3>
            </div>
            <div class="device-control-grid">
            <div class="device-card-wrapper" v-for="device in devices" :key="device.title">
              <div class="card device-card shadow h-100">
                <img :src="device.img" :alt="device.alt" class="card-img-top img-fluid">
                <div class="card-body">
                  <h5 class="card-title text-center">{{ device.title }}</h5>
                  
                  <!-- 空调详细信息 -->
                  <div v-if="device.title === 'Air Conditioner'" class="device-details">
                    <div class="detail-item">
                      <span class="detail-label">Status:</span>
                      <span class="detail-value" :class="device.status === 'On' ? 'text-success' : 'text-muted'">
                        {{ device.status }}
                      </span>
                    </div>
                    <div class="detail-item">
                      <span class="detail-label">Temperature:</span>
                      <span class="detail-value">{{ device.temperature }}°C</span>
                    </div>
                  </div>
                  
                  <!-- 灯光详细信息 -->
                  <div v-else-if="device.title === 'Lights'" class="device-details">
                    <div class="detail-item">
                      <span class="detail-label">Status:</span>
                      <span class="detail-value" :class="device.lightsOn > 0 ? 'text-success' : 'text-muted'">
                        {{ getLightModeText(device.status) }}
                      </span>
                    </div>
                    <div class="detail-item">
                      <span class="detail-label">Lights On:</span>
                      <span class="detail-value">{{ device.lightsOn }}</span>
                    </div>
                  </div>
                  
                  <!-- 门锁详细信息 -->
                  <div v-else-if="device.title === 'Door Lock'" class="device-details">
                    <div class="detail-item">
                      <span class="detail-label">Status:</span>
                      <span class="detail-value" :class="device.locked ? 'text-success' : 'text-danger'">
                        {{ device.locked ? 'Locked' : 'Unlocked' }}
                      </span>
                    </div>
                    <div class="detail-item">
                      <span class="detail-label">Condition:</span>
                      <span class="detail-value" :class="device.normal ? 'text-success' : 'text-danger'">
                        {{ device.normal ? 'Normal' : 'Abnormal' }}
                      </span>
                    </div>
                  </div>
                  
                  <!-- 窗帘详细信息 -->
                  <div v-else-if="device.title === 'Curtain'" class="device-details">
                    <div class="detail-item">
                      <span class="detail-label">Status:</span>
                      <span class="detail-value">{{ device.positionStatus }}</span>
                    </div>
                    <div class="detail-item">
                      <span class="detail-label">Position:</span>
                      <span class="detail-value">{{ device.position }}%</span>
                    </div>
                  </div>
                  
                  <div class="text-center mt-3">
                    <router-link :to="device.link" class="btn btn-primary w-100">Enter Control</router-link>
                  </div>
                </div>
              </div>
            </div>
            </div>
          </div>
        </section>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue';
import mqtt from 'mqtt';
import axios from 'axios';
import { marked } from 'marked';
import TemperatureMonitor from '../components/TemperatureMonitorSimple.vue';

export default {
  name: 'Home',
  components: {
    TemperatureMonitor
  },
  setup() {
    const currentDate = ref('');
    const mqttClient = ref(null);
    const aiInput = ref('');
    const aiResponse = ref('');
    const isAsking = ref(false);
    const aiError = ref('');

    const devices = ref([
      { 
        title: 'Air Conditioner', 
        img: '/aircon.png', 
        alt: 'Air Conditioner', 
        status: 'Off', 
        link: '/aircon',
        mode: 'auto',
        temperature: 25,
        fanSpeed: 'medium',
        swing: 'auto'
      },
      { 
        title: 'Lights', 
        img: '/light.png', 
        alt: 'Light', 
        status: 'Off', 
        link: '/light',
        lightsOn: 0,
        activeLights: []
      },
      { 
        title: 'Door Lock', 
        img: '/door.png', 
        alt: 'Door Lock', 
        status: 'Unlocked', 
        link: '/door',
        locked: false,
        normal: true
      },
      { 
        title: 'Curtain', 
        img: '/curtain.png', 
        alt: 'Curtain', 
        status: 'Closed', 
        link: '/curtain',
        position: 0,
        positionStatus: 'Closed'
      }
    ]);

    const scrollToSection = (sectionId) => {
      const element = document.getElementById(sectionId);
      if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    };

    const getLightModeText = (mode) => {
      const modeMap = {
        'custom': 'Custom',
        'bright': 'Bright',
        'sleep': 'Sleep',
        'normal': 'Normal'
      };
      return modeMap[mode] || mode;
    };

    const updateDateTime = () => {
      currentDate.value = new Date().toLocaleString();
    };

    const updateDeviceStates = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/states');
        const data = response.data;

        devices.value[0].status = data.aircon.power === 'on' ? 'On' : 'Off';
        devices.value[0].mode = data.aircon.mode;
        devices.value[0].temperature = data.aircon.temperature;
        devices.value[0].fanSpeed = data.aircon.fan_speed;
        devices.value[0].swing = data.aircon.fan_direction;

        const lightsOn = Object.values(data.lights).filter(v => v === true).length;
        const activeLights = Object.keys(data.lights)
          .filter(key => key !== 'mode' && data.lights[key] === true)
          .map(key => `Light ${key}`);
        devices.value[1].status = data.lights.mode; // 显示Select Mode的数据
        devices.value[1].lightsOn = lightsOn;
        devices.value[1].activeLights = activeLights;

        devices.value[2].status = data.lock.locked ? 'Locked' : 'Unlocked';
        devices.value[2].locked = data.lock.locked;
        
        const savedCondition = localStorage.getItem('doorLockCondition');
        devices.value[2].normal = savedCondition !== 'abnormal';

        const position = data.curtain.position;
        devices.value[3].status = position > 50 ? 'Open' : position > 0 ? 'Partially Open' : 'Closed';
        devices.value[3].position = position;
        devices.value[3].positionStatus = position > 50 ? 'Open' : position > 0 ? 'Partially Open' : 'Closed';
      } catch (error) {
        console.error('Failed to fetch device states:', error);
      }
    };

    const initMQTT = () => {
      try {
        console.log('Attempting to connect to MQTT broker...');
        mqttClient.value = mqtt.connect('ws://localhost:1883', {
          reconnectPeriod: 5000,
          connectTimeout: 10000
        });

        mqttClient.value.on('connect', () => {
          console.log('Connected to MQTT server');
          mqttClient.value.subscribe('aircon/prediction/gpt', { qos: 1 }, (err) => {
            if (err) console.error('Subscribe error:', err);
          });
          mqttClient.value.subscribe('door/condition', { qos: 1 }, (err) => {
            if (err) console.error('Subscribe error:', err);
          });
        });

        mqttClient.value.on('error', (error) => {
          console.error('MQTT connection error:', error);
        });

        mqttClient.value.on('reconnect', () => {
          console.log('Attempting to reconnect to MQTT broker...');
        });

        mqttClient.value.on('offline', () => {
          console.log('MQTT broker offline');
        });

        mqttClient.value.on('message', (topic, payload) => {
          try {
            const message = payload.toString();
            console.log('MQTT message received:', topic, message);

            if (topic === 'door/condition') {
              const condition = message === 'abnormal' ? false : true;
              devices.value[2].normal = condition;
              localStorage.setItem('doorLockCondition', message);
            }
          } catch (err) {
            console.error('Error processing MQTT data:', err);
          }
        });
      } catch (err) {
        console.error('MQTT initialization error:', err);
      }
    };

    const formatAIResponse = (text) => {
      try {
        return marked(text);
      } catch (err) {
        console.error('Error formatting AI response:', err);
        return text;
      }
    };

    const askAI = async () => {
      if (!aiInput.value.trim()) return;

      isAsking.value = true;
      aiResponse.value = '';
      aiError.value = '';

      try {
        const res = await axios.post('https://api.deepseek.com/v1/chat/completions', {
          model: "deepseek-chat",
          messages: [
            {
              role: "user",
              content: aiInput.value
            }
          ]
        }, {
          headers: {
            'Authorization': 'Bearer sk-a5b6cd687f49463b996ef10cfc558403',
            'Content-Type': 'application/json'
          },
          timeout: 30000
        });

        if (res.data.choices && res.data.choices.length > 0) {
          const rawResponse = res.data.choices[0].message.content;
          aiResponse.value = formatAIResponse(rawResponse);
        } else {
          aiResponse.value = 'No response from DeepSeek';
        }
      } catch (err) {
        console.error('DeepSeek request failed:', err);
        if (err.code === 'ECONNABORTED') {
          aiError.value = 'Request timed out. Please try again later.';
        } else if (err.response) {
          aiError.value = `Error: ${err.response.data.error?.message || 'Unknown error'}`;
        } else if (err.request) {
          aiError.value = 'No response received from DeepSeek. Please check your network.';
        } else {
          aiError.value = 'An error occurred while setting up the request. Please try again later.';
        }
      } finally {
        isAsking.value = false;
      }
    };

    let dateInterval = null;
    let stateInterval = null;

    onMounted(() => {
      updateDateTime();
      dateInterval = setInterval(updateDateTime, 1000);

      updateDeviceStates();
      stateInterval = setInterval(updateDeviceStates, 5000);

      initMQTT();
    });

    onUnmounted(() => {
      if (dateInterval) clearInterval(dateInterval);
      if (stateInterval) clearInterval(stateInterval);

      if (mqttClient.value) {
        try {
          mqttClient.value.end();
        } catch (err) {
          console.error('Error disconnecting MQTT:', err);
        }
      }
    });

    return {
      currentDate,
      devices,
      aiInput,
      aiResponse,
      isAsking,
      askAI,
      aiError,
      scrollToSection,
      getLightModeText
    };
  }
};
</script>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 20%;
  height: 100vh;
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  color: white;
  z-index: 1000;
  box-shadow: 4px 0 12px rgba(0, 0, 0, 0.15);
  overflow-y: auto;
}

.sidebar-nav {
  padding: 80px 24px 24px;
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-item {
  margin-bottom: 8px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  color: white;
  text-decoration: none;
  border-radius: 10px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateX(8px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.nav-link:active {
  transform: translateX(4px);
}

.main-content {
  width: 80%;
  margin-left: 20%;
  min-height: 100vh;
}

.content-wrapper {
  width: 100%;
  max-width: 100%;
  margin: 0;
}

.welcome-header {
  height: 280px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 16px;
  margin-bottom: 40px;
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
}

.section-container {
  width: 100%;
  margin: 0 0 40px 0;
  padding: 0;
}

.section-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.section-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.section-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 24px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: white;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-icon {
  font-size: 1.8rem;
}

.section-body {
  padding: 32px;
}

.device-control-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 24px 32px;
  border-radius: 16px 16px 0 0;
  margin-bottom: 0;
}

.device-control-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: white;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.device-control-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  padding: 32px;
  background: white;
  border-radius: 0 0 16px 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.device-card-wrapper {
  display: flex;
  flex-direction: column;
}

.card-img-top {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 16rem;
  padding: 1rem;
  background-color: #f8f9fa;
  object-fit: contain;
}

img {
  max-width: 100%;
  max-height: 100%;
}

.device-card {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  overflow: hidden;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.device-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
}

.device-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  font-weight: 500;
  color: #6c757d;
  font-size: 0.9rem;
}

.detail-value {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.95rem;
  text-align: right;
}

.text-success {
  color: #28a745;
}

.text-danger {
  color: #dc3545;
}

.text-muted {
  color: #6c757d;
}

.ai-response-title {
  color: #2563eb;
  font-weight: 600;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid #e5e7eb;
}

:deep(.ai-response-content) {
  background: #f8fafc;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  line-height: 1.6;
  font-size: 1rem;
  color: #1e293b;
}

:deep(.ai-response-content p) {
  margin-bottom: 1rem;
}

:deep(.ai-response-content code) {
  background: #e2e8f0;
  padding: 0.2em 0.4em;
  border-radius: 4px;
  font-size: 0.9em;
  font-family: ui-monospace, monospace;
}

:deep(.ai-response-content pre) {
  background: #1e293b;
  color: #e2e8f0;
  padding: 1rem;
  border-radius: 6px;
  overflow-x: auto;
  margin: 1rem 0;
}

:deep(.ai-response-content pre code) {
  background: transparent;
  color: inherit;
  padding: 0;
  border-radius: 0;
}

:deep(.ai-response-content ul), 
:deep(.ai-response-content ol) {
  margin: 1rem 0;
  padding-left: 1.5rem;
}

:deep(.ai-response-content li) {
  margin: 0.5rem 0;
}

:deep(.ai-response-content h1), 
:deep(.ai-response-content h2), 
:deep(.ai-response-content h3), 
:deep(.ai-response-content h4) {
  margin: 1.5rem 0 1rem;
  color: #1e293b;
  font-weight: 600;
  line-height: 1.3;
}

:deep(.ai-response-content h1) { font-size: 1.5rem; }
:deep(.ai-response-content h2) { font-size: 1.3rem; }
:deep(.ai-response-content h3) { font-size: 1.2rem; }
:deep(.ai-response-content h4) { font-size: 1.1rem; }

:deep(.ai-response-content blockquote) {
  border-left: 4px solid #94a3b8;
  margin: 1rem 0;
  padding: 0.5rem 0 0.5rem 1rem;
  color: #64748b;
  font-style: italic;
}

:deep(.ai-response-content table) {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0;
}

:deep(.ai-response-content th),
:deep(.ai-response-content td) {
  border: 1px solid #e2e8f0;
  padding: 0.5rem;
  text-align: left;
}

:deep(.ai-response-content th) {
  background: #f1f5f9;
  font-weight: 600;
}

:deep(.ai-response-content tr:nth-child(even)) {
  background: #f8fafc;
}

@media (max-width: 1200px) {
  .device-control-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .section-header {
    padding: 20px 24px;
  }
  
  .section-body {
    padding: 24px;
  }
  
  .device-control-grid {
    padding: 24px;
  }
}

@media (max-width: 768px) {
  .sidebar {
    width: 100%;
    height: auto;
    position: relative;
    background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  }

  .sidebar-nav {
    padding: 20px;
  }

  .nav-link {
    padding: 12px 16px;
    gap: 10px;
  }

  .main-content {
    width: 100%;
    margin-left: 0;
  }

  .content-wrapper {
    width: 100%;
    max-width: 100%;
  }

  .section-container {
    width: 100%;
  }

  .device-control-grid {
    grid-template-columns: 1fr;
    padding: 20px;
  }

  .welcome-header {
    height: auto;
    padding: 40px 20px;
  }
  
  .section-header {
    padding: 16px 20px;
  }
  
  .section-body {
    padding: 20px;
  }
  
  .section-title {
    font-size: 1.25rem;
  }
  
  .section-icon {
    font-size: 1.5rem;
  }
}
</style>