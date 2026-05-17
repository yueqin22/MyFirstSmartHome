<template>
  <div class="door-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="door-icon">🔒</span>
        Door Lock Control
      </h2>
      
      <div class="door-layout">
        <!-- 第一行：Lock Control 和 Lock Status -->
        <div class="row">
          <!-- 控制开关 -->
          <div class="door-card lock-control-card">
            <div class="card-header">
              <h3>Lock Control</h3>
            </div>
            <div class="card-body">
              <div class="switch-container">
                <input 
                  class="door-switch" 
                  type="checkbox" 
                  id="doorLockSwitch" 
                  v-model="doorLockStatus" 
                  role="switch"
                  @change="toggleDoorLock"
                >
                <label 
                  class="switch-label" 
                  for="doorLockSwitch"
                  :class="{ 'active': doorLockStatus }"
                >
                  <span class="switch-text">{{ doorLockStatus ? 'LOCK' : 'UNLOCK' }}</span>
                </label>
              </div>
            </div>
          </div>

          <!-- 状态信息 -->
          <div class="door-card lock-status-card">
            <div class="card-header">
              <h3>Lock Status</h3>
            </div>
            <div class="card-body">
              <div class="status-info text-center">
                <div class="status-label">Door Lock Condition</div>
                <div class="status-value"
                     :class="{ 
                       'text-green-500': doorLockStatus && !doorAlert, 
                       'text-red-500': !doorLockStatus && !doorAlert,
                       'text-yellow-500': doorAlert 
                     }">
                  {{ doorLockStatus ? 'LOCKED' : 'UNLOCKED' }}
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 第二行：System Condition -->
        <div class="row">
          <!-- 异常状态卡片 -->
          <div class="door-card system-condition-card">
            <div class="card-header">
              <h3>System Condition</h3>
            </div>
            <div class="card-body">
              <div 
                class="condition-card transition-all duration-300"
                :class="{ 
                  'bg-green-50 border border-green-200': !doorAlert,
                  'bg-red-50 border border-red-200 animate-pulse': doorAlert
                }"
              >
                <div class="flex items-center">
                  <div class="flex-shrink-0">
                    <i 
                      class="fa text-xl"
                      :class="{ 
                        'fa-check-circle text-green-500': !doorAlert,
                        'fa-exclamation-triangle text-red-500': doorAlert
                      }"
                    ></i>
                  </div>
                  <div class="ml-3 flex-1">
                    <h3 class="text-sm font-medium"
                        :class="{ 
                          'text-green-800': !doorAlert,
                          'text-red-800': doorAlert
                        }">
                      {{ doorAlert ? 'Abnormal Condition' : 'Normal Condition' }}
                    </h3>
                    <div class="mt-1 text-sm"
                         :class="{ 
                           'text-green-700': !doorAlert,
                           'text-red-700': doorAlert
                         }">
                      {{ doorAlert ? alertMessage : 'The door lock system is operating normally' }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 按钮区域 -->
      <div class="button-group">
        <button class="set-settings-btn" @click="setSettings" :disabled="isLoading">
          <span class="btn-icon">⚙️</span>
          {{ isLoading ? 'Setting...' : 'Set Settings' }}
        </button>
        <button class="simulate-btn" @click="simulateAlert">
          <span class="btn-icon">⚠️</span>
          Simulate Abnormal
        </button>
      </div>
    </div>

    <!-- Success Modal -->
    <div v-if="showSuccessModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Success</h3>
          <button class="close-btn" @click="closeModal">&times;</button>
        </div>
        <div class="modal-body">
          <div class="success-icon">✅</div>
          <p>Door lock settings updated successfully!</p>
        </div>
        <div class="modal-footer">
          <button class="modal-btn cancel" @click="closeModal">Cancel</button>
          <button class="modal-btn home" @click="goToHome">Back to Home</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount } from 'vue';
import axios from 'axios';
import mqtt from 'mqtt';

export default {
  name: 'Door',
  setup() {
    const doorLockStatus = ref(false);
    const doorAlert = ref(false);
    const alertMessage = ref('');
    const mqttClient = ref(null);
    const isLoading = ref(false);
    const showSuccessModal = ref(false);

    let interval = null;

    const fetchLockState = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/states');
        doorLockStatus.value = response.data.lock.locked;
        
        const savedCondition = localStorage.getItem('doorLockCondition');
        if (savedCondition === 'abnormal') {
          doorAlert.value = true;
          alertMessage.value = 'Door lock mechanism jammed detected!';
        }
      } catch (error) {
        console.error('Failed to fetch lock state:', error);
      }
    };

    const toggleDoorLock = async () => {
      try {
        await axios.post('http://localhost:5000/api/states/lock', {
          locked: doorLockStatus.value
        });
      } catch (error) {
        console.error('Failed to update lock state:', error);
        doorLockStatus.value = !doorLockStatus.value;
      }
    };

    const setSettings = async () => {
      isLoading.value = true;
      try {
        await axios.post('http://localhost:5000/api/states/lock', {
          locked: doorLockStatus.value
        });
        // 保存成功后刷新状态
        await fetchLockState();
        // 显示成功弹窗
        showSuccessModal.value = true;
      } catch (error) {
        console.error('Failed to update lock settings:', error);
      } finally {
        isLoading.value = false;
      }
    };

    const simulateAlert = () => {
      doorAlert.value = !doorAlert.value;
      alertMessage.value = doorAlert.value ?
        'Door lock mechanism jammed detected!' : '';
      
      const condition = doorAlert.value ? 'abnormal' : 'normal';
      localStorage.setItem('doorLockCondition', condition);
      
      if (mqttClient.value && mqttClient.value.connected) {
        mqttClient.value.publish('door/condition', condition, { qos: 1 });
      }
    };

    const closeModal = () => {
      showSuccessModal.value = false;
    };

    const goToHome = () => {
      window.location.href = '/';
    };

    const initMQTT = () => {
      try {
        console.log('Connecting to MQTT broker for door lock...');
        mqttClient.value = mqtt.connect('ws://localhost:1883', {
          reconnectPeriod: 5000,
          connectTimeout: 10000
        });

        mqttClient.value.on('connect', () => {
          console.log('Connected to MQTT broker for door lock');
          mqttClient.value.subscribe('door/condition', { qos: 1 }, (err) => {
            if (err) console.error('Subscribe error:', err);
          });
        });

        mqttClient.value.on('message', (topic, payload) => {
          try {
            const message = payload.toString();
            console.log('MQTT message received:', topic, message);

            if (topic === 'door/condition') {
              doorAlert.value = message === 'abnormal';
              alertMessage.value = doorAlert.value ?
                'Door lock mechanism jammed detected!' : '';
              localStorage.setItem('doorLockCondition', message);
            }
          } catch (err) {
            console.error('Error processing MQTT data:', err);
          }
        });

        mqttClient.value.on('error', (error) => {
          console.error('MQTT connection error:', error);
        });
      } catch (err) {
        console.error('MQTT initialization error:', err);
      }
    };

    onMounted(() => {
      fetchLockState();
      interval = setInterval(fetchLockState, 30000);
      initMQTT();
    });

    onBeforeUnmount(() => {
      clearInterval(interval);
      if (mqttClient.value) {
        try {
          mqttClient.value.end();
        } catch (err) {
          console.error('Error disconnecting MQTT:', err);
        }
      }
    });

    return {
      doorLockStatus,
      doorAlert,
      alertMessage,
      isLoading,
      showSuccessModal,
      toggleDoorLock,
      setSettings,
      simulateAlert,
      closeModal,
      goToHome
    };
  }
}
</script>

<style scoped>
.door-page {
  min-height: 100vh;
  padding: 2px 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 20px;
}

.door-icon {
  font-size: 2rem;
  margin-right: 15px;
  vertical-align: middle;
}

h2 {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 3rem;
  text-align: center;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.door-layout {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 40px;
}

.door-layout .row {
  display: flex;
  gap: 24px;
  width: 100%;
}

.lock-control-card,
.lock-status-card {
  flex: 1;
  min-width: 300px;
}

.system-condition-card {
  width: 100%;
}

.door-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.door-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 32px rgba(102, 126, 234, 0.2);
}

.card-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  text-align: center;
  border-bottom: none;
}

.card-header h3 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.card-body {
  padding: 24px;
  min-height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Door Visualization */
.door-visualization {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Switch Styles */
.switch-container {
  position: relative;
  display: inline-block;
  width: 120px;
  height: 60px;
}

.door-switch {
  opacity: 0;
  width: 0;
  height: 0;
}

.switch-label {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #e0e0e0;
  transition: .4s;
  border-radius: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2);
}

.switch-label:before {
  position: absolute;
  content: "";
  height: 50px;
  width: 50px;
  left: 5px;
  bottom: 5px;
  background-color: white;
  transition: .4s;
  border-radius: 50%;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
}

.door-switch:checked + .switch-label {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: inset 0 2px 4px rgba(102, 126, 234, 0.3);
}

.door-switch:checked + .switch-label:before {
  transform: translateX(60px);
}

.switch-text {
  font-size: 1.2rem;
  font-weight: 600;
  color: #666;
  transition: all 0.3s ease;
  position: relative;
  z-index: 1;
}

.door-switch:checked + .switch-label .switch-text {
  color: white;
}

/* Status Info */
.status-info {
  text-align: center;
  width: 100%;
}

.status-label {
  font-size: 1rem;
  font-weight: 500;
  color: #6b7280;
  margin-bottom: 8px;
}

.status-value {
  font-size: 2.5rem;
  font-weight: 700;
  min-width: 60px;
  text-align: center;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* Condition Card */
.condition-card {
  width: 100%;
  padding: 16px;
  border-radius: 12px;
  transition: all 0.3s ease;
}

/* Button Group */
.button-group {
  display: flex;
  gap: 20px;
  justify-content: center;
  flex-wrap: wrap;
}

/* Set Settings Button */
.set-settings-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 18px 36px;
  font-size: 1.2rem;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 6px 18px rgba(102, 126, 234, 0.3);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.set-settings-btn:hover:not(:disabled) {
  transform: translateY(-4px);
  box-shadow: 0 10px 24px rgba(102, 126, 234, 0.4);
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

.set-settings-btn:active:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(102, 126, 234, 0.3);
}

.set-settings-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

/* Simulate Button */
.simulate-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: linear-gradient(135deg, #f59e0b 0%, #ef4444 100%);
  color: white;
  border: none;
  padding: 18px 36px;
  font-size: 1.2rem;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.3);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.simulate-btn:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 24px rgba(245, 158, 11, 0.4);
  background: linear-gradient(135deg, #ef4444 0%, #f59e0b 100%);
}

.simulate-btn:active {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(245, 158, 11, 0.3);
}

.btn-icon {
  font-size: 1.4rem;
}

/* Success Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.3s ease;
}

.modal-content {
  background: white;
  border-radius: 20px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
  width: 90%;
  max-width: 400px;
  overflow: hidden;
  animation: slideIn 0.3s ease;
}

.modal-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: none;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 600;
}

.close-btn {
  background: none;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.2s ease;
}

.close-btn:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

.modal-body {
  padding: 32px 24px;
  text-align: center;
}

.success-icon {
  font-size: 4rem;
  margin-bottom: 20px;
  animation: bounce 0.6s ease;
}

.modal-body p {
  font-size: 1.1rem;
  color: #2c3e50;
  margin: 0;
  line-height: 1.5;
}

.modal-footer {
  padding: 0 24px 24px;
  display: flex;
  gap: 12px;
  justify-content: center;
}

.modal-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  max-width: 180px;
  text-align: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.modal-btn.cancel {
  background-color: #e0e0e0;
  color: #333;
}

.modal-btn.cancel:hover {
  background-color: #d0d0d0;
  transform: translateY(-2px);
}

.modal-btn.home {
  background-color: #667eea;
  color: white;
}

.modal-btn.home:hover {
  background-color: #764ba2;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* Animations */
@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideIn {
  from {
    transform: translateY(-50px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-20px);
  }
  60% {
    transform: translateY(-10px);
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .door-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .door-layout .row {
    flex-direction: column;
  }

  .lock-control-card,
  .lock-status-card {
    width: 100%;
  }

  .card-header h3 {
    font-size: 1.2rem;
  }

  .card-body {
    padding: 20px;
  }

  .switch-container {
    width: 100px;
    height: 50px;
  }

  .switch-label:before {
    height: 40px;
    width: 40px;
  }

  .door-switch:checked + .switch-label:before {
    transform: translateX(50px);
  }

  .status-value {
    font-size: 2rem;
  }

  .button-group {
    flex-direction: column;
    align-items: center;
  }

  .set-settings-btn,
  .simulate-btn {
    padding: 16px 32px;
    font-size: 1.1rem;
    width: 100%;
    max-width: 300px;
  }

  .modal-content {
    width: 95%;
    max-width: 350px;
  }

  .modal-body {
    padding: 24px 20px;
  }

  .success-icon {
    font-size: 3rem;
  }

  .modal-btn {
    padding: 10px 20px;
    font-size: 0.9rem;
    max-width: 160px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
}

/* Utility Classes */
.bg-gray-100 {
  background-color: #f8f9fa;
}

.rounded-lg {
  border-radius: 12px;
}

.shadow-sm {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.bg-white {
  background-color: white;
}

.bg-green-50 {
  background-color: #d1fae5;
}

.bg-red-50 {
  background-color: #fee2e2;
}

.border-green-200 {
  border-color: #a7f3d0;
}

.border-red-200 {
  border-color: #fca5a5;
}

.text-green-500 {
  color: #10b981;
}

.text-red-500 {
  color: #ef4444;
}

.text-yellow-500 {
  color: #f59e0b;
}

.text-green-800 {
  color: #065f46;
}

.text-red-800 {
  color: #991b1b;
}

.text-gray-600 {
  color: #6b7280;
}

.text-gray-700 {
  color: #374151;
}

.text-sm {
  font-size: 0.875rem;
}

.font-medium {
  font-weight: 500;
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}
</style>