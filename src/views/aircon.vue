<template>
  <div class="aircon-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="aircon-icon">❄️</span>
        Air Conditioner Control
      </h2>
      
      <div class="aircon-grid">
        <!-- Turn On/Off Card -->
        <div class="aircon-card">
          <div class="card-header">
            <h3>Turn On/Off</h3>
          </div>
          <div class="card-body">
            <div class="switch-container">
              <input 
                class="aircon-switch" 
                type="checkbox" 
                id="airconSwitch" 
                v-model="airconStatus"
                role="switch"
              >
              <label 
                class="switch-label" 
                for="airconSwitch"
                :class="{ 'active': airconStatus }"
              >
                <span class="switch-text">{{ airconStatus ? 'ON' : 'OFF' }}</span>
              </label>
            </div>
          </div>
        </div>

        <!-- Mode Card -->
        <div class="aircon-card">
          <div class="card-header">
            <h3>Mode</h3>
          </div>
          <div class="card-body">
            <select class="aircon-select" v-model="mode">
              <option value="cool">Cooling ❄️</option>
              <option value="heat">Heating 🔥</option>
              <option value="auto">Auto 🌬️</option>
            </select>
          </div>
        </div>

        <!-- Temperature Card -->
        <div class="aircon-card">
          <div class="card-header">
            <h3>Temperature (°C)</h3>
          </div>
          <div class="card-body">
            <div class="temperature-control">
              <button 
                class="temp-btn decrease" 
                @click="decreaseTemperature"
                :disabled="temperature <= 16"
              >
                <span>-</span>
              </button>
              <span class="temperature-display">{{ temperature }}</span>
              <button 
                class="temp-btn increase" 
                @click="increaseTemperature"
                :disabled="temperature >= 30"
              >
                <span>+</span>
              </button>
            </div>
          </div>
        </div>

        <!-- Fan Speed Card -->
        <div class="aircon-card">
          <div class="card-header">
            <h3>Fan Speed</h3>
          </div>
          <div class="card-body">
            <select class="aircon-select" v-model="fanSpeed">
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>
        </div>

        <!-- Swing Card -->
        <div class="aircon-card">
          <div class="card-header">
            <h3>Swing</h3>
          </div>
          <div class="card-body">
            <select class="aircon-select" v-model="swing">
              <option value="auto">Auto</option>
              <option value="up">Up</option>
              <option value="middle">Middle</option>
              <option value="down">Down</option>
            </select>
          </div>
        </div>
      </div>

      <button class="set-settings-btn" @click="setSettings" :disabled="isLoading">
        <span class="btn-icon">⚙️</span>
        {{ isLoading ? 'Setting...' : 'Set Settings' }}
      </button>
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
          <p>Air conditioner settings updated successfully!</p>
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

export default {
  name: 'Aircon',
  setup() {
    const airconStatus = ref(false);
    const mode = ref('auto');
    const temperature = ref(25);
    const fanSpeed = ref('medium');
    const swing = ref('auto');
    const isLoading = ref(false);
    const showSuccessModal = ref(false);

    let interval = null;

    const fetchAirconState = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/states');
        const data = response.data.aircon;

        airconStatus.value = data.power === 'on';
        mode.value = data.mode;
        temperature.value = Number(data.temperature);
        fanSpeed.value = data.fan_speed;
        swing.value = data.fan_direction;
      } catch (error) {
        console.error('Failed to fetch aircon state:', error);
      }
    };

    const setSettings = async () => {
      isLoading.value = true;
      try {
        await axios.post('http://localhost:5000/api/states/aircon', {
          power: airconStatus.value ? 'on' : 'off',
          mode: mode.value,
          temperature: temperature.value,
          fan_speed: fanSpeed.value,
          fan_direction: swing.value
        });
        // 保存成功后刷新状态
        await fetchAirconState();
        // 显示成功弹窗
        showSuccessModal.value = true;
      } catch (error) {
        console.error('Failed to update aircon state:', error);
      } finally {
        isLoading.value = false;
      }
    };

    const increaseTemperature = () => {
      if (temperature.value < 30) {
        temperature.value++;
      }
    };

    const decreaseTemperature = () => {
      if (temperature.value > 16) {
        temperature.value--;
      }
    };

    const closeModal = () => {
      showSuccessModal.value = false;
    };

    const goToHome = () => {
      window.location.href = '/';
    };

    onMounted(() => {
      fetchAirconState();
      // 增加刷新间隔，从2秒改为30秒
      interval = setInterval(fetchAirconState, 30000);
    });

    onBeforeUnmount(() => {
      clearInterval(interval);
    });

    return {
      airconStatus,
      mode,
      temperature,
      fanSpeed,
      swing,
      isLoading,
      showSuccessModal,
      setSettings,
      increaseTemperature,
      decreaseTemperature,
      closeModal,
      goToHome
    };
  }
}
</script>

<style scoped>
.aircon-page {
  min-height: 100vh;
  padding: 2px 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 20px;
}

.aircon-icon {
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

.aircon-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
}

.aircon-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.aircon-card:hover {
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
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 120px;
}

/* Switch Styles */
.switch-container {
  position: relative;
  display: inline-block;
  width: 120px;
  height: 60px;
}

.aircon-switch {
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

.aircon-switch:checked + .switch-label {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: inset 0 2px 4px rgba(102, 126, 234, 0.3);
}

.aircon-switch:checked + .switch-label:before {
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

.aircon-switch:checked + .switch-label .switch-text {
  color: white;
}

/* Select Styles */
.aircon-select {
  width: 100%;
  padding: 14px 18px;
  font-size: 1rem;
  font-weight: 500;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  background-color: #f8f9fa;
  transition: all 0.3s ease;
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='%23666' viewBox='0 0 16 16'%3E%3Cpath d='M8 11l-4-4h8l-4 4z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 18px center;
  background-size: 16px;
}

.aircon-select:focus {
  outline: none;
  border-color: #667eea;
  background-color: white;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  transform: translateY(-1px);
}

/* Temperature Control */
.temperature-control {
  display: flex;
  align-items: center;
  gap: 20px;
  width: 100%;
  max-width: 200px;
}

.temp-btn {
  width: 50px;
  height: 50px;
  border: 2px solid #667eea;
  border-radius: 50%;
  background-color: white;
  color: #667eea;
  font-size: 1.5rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.temp-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.temp-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  border-color: #ccc;
  color: #ccc;
}

.temperature-display {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c3e50;
  min-width: 60px;
  text-align: center;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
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
  margin: 0 auto;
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
  .aircon-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .aircon-grid {
    grid-template-columns: 1fr;
    gap: 16px;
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

  .aircon-switch:checked + .switch-label:before {
    transform: translateX(50px);
  }

  .temperature-display {
    font-size: 2rem;
  }

  .temp-btn {
    width: 45px;
    height: 45px;
  }

  .set-settings-btn {
    padding: 16px 32px;
    font-size: 1.1rem;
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

@media (min-width: 769px) and (max-width: 1024px) {
  .aircon-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>