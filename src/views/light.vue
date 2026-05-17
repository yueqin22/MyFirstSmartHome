<template>
  <div class="light-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="light-icon">💡</span>
        Light Control
      </h2>
      
      <div class="light-grid">
        <!-- Select Lights Card -->
        <div class="light-card">
          <div class="card-header">
            <h3>Select Lights</h3>
          </div>
          <div class="card-body">
            <div v-for="light in lights" :key="light.id" class="form-check">
              <input
                class="form-check-input"
                type="checkbox"
                :id="`light-${light.id}`"
                :value="light.id"
                v-model="selectedLights"
                :disabled="mode !== 'custom'"
              >
              <label class="form-check-label" :for="`light-${light.id}`">
                Light {{ light.id }}
              </label>
            </div>
          </div>
        </div>

        <!-- Select Mode Card -->
        <div class="light-card">
          <div class="card-header">
            <h3>Select Mode</h3>
          </div>
          <div class="card-body">
            <select class="light-select" v-model="mode" @change="updateMode">
              <option value="custom">Custom</option>
              <option value="bright">Bright💡💡💡💡💡</option>
              <option value="sleep">Sleep💡</option>
              <option value="normal">Normal💡💡💡</option>
            </select>
          </div>
        </div>

        <!-- Color Temperature Card -->
        <div class="light-card">
          <div class="card-header">
            <h3>Color Temperature</h3>
          </div>
          <div class="card-body">
            <select class="light-select" v-model="colorTemp">
              <option value="natural">Natural Light 🌞</option>
              <option value="warm">Warm Light 🏮</option>
              <option value="cool">Cool Light 🌀</option>
            </select>
          </div>
        </div>
      </div>

      <button class="set-settings-btn" @click="setLightSettings" :disabled="isLoading">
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
          <p>Light settings updated successfully!</p>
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
  name: 'Light',
  setup() {
    const lights = ref([
      { id: 1 }, { id: 2 }, { id: 3 }, { id: 4 }, { id: 5 }
    ]);
    const selectedLights = ref([]);
    const mode = ref('custom');
    const colorTemp = ref('natural');
    const isLoading = ref(false);
    const showSuccessModal = ref(false);

    let interval = null;

    const fetchLightStates = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/states');
        const data = response.data.lights;

        selectedLights.value = Object.keys(data)
          .filter(id => id !== 'mode' && data[id])
          .map(Number);

        mode.value = data.mode;
      } catch (error) {
        console.error('Failed to fetch light states:', error);
      }
    };

    const updateMode = async () => {
      const newState = { mode: mode.value };
      if (mode.value !== 'custom') {
        const lightCount = mode.value === 'bright' ? 5 :
                         mode.value === 'normal' ? 3 : 1;
        for (let i = 1; i <= 5; i++) {
          newState[i] = i <= lightCount;
        }
      }
      try {
        await axios.post('http://localhost:5000/api/states/lights', newState);
        fetchLightStates();
      } catch (error) {
        console.error('Failed to update light mode:', error);
      }
    };

    const setLightSettings = async () => {
      isLoading.value = true;
      const newState = { mode: mode.value };
      for (let i = 1; i <= 5; i++) {
        newState[i] = selectedLights.value.includes(i);
      }
      try {
        await axios.post('http://localhost:5000/api/states/lights', newState);
        // 保存成功后刷新状态
        await fetchLightStates();
        // 显示成功弹窗
        showSuccessModal.value = true;
      } catch (error) {
        console.error('Failed to update light settings:', error);
      } finally {
        isLoading.value = false;
      }
    };

    const closeModal = () => {
      showSuccessModal.value = false;
    };

    const goToHome = () => {
      window.location.href = '/';
    };

    onMounted(() => {
      fetchLightStates();
      // 增加刷新间隔，从2秒改为30秒
      interval = setInterval(fetchLightStates, 30000);
    });

    onBeforeUnmount(() => {
      clearInterval(interval);
    });

    return {
      lights,
      selectedLights,
      mode,
      colorTemp,
      isLoading,
      showSuccessModal,
      updateMode,
      setLightSettings,
      closeModal,
      goToHome
    };
  }
}
</script>

<style scoped>
.light-page {
  min-height: 100vh;
  padding: 2px 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 20px;
}

.light-icon {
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

.light-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
}

.light-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.light-card:hover {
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
}

.form-check {
  margin-bottom: 0.75rem;
  padding: 0.5rem;
  border-radius: 6px;
  transition: background-color 0.2s ease;
}

.form-check:hover {
  background-color: #f8f9fa;
}

.form-check-input {
  width: 1.3em;
  height: 1.3em;
  cursor: pointer;
  margin-top: 0.25rem;
}

.form-check-input:checked {
  background-color: #667eea;
  border-color: #667eea;
}

.form-check-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-check-label {
  font-size: 1rem;
  font-weight: 500;
  color: #495057;
  margin-left: 0.5rem;
  cursor: pointer;
}

/* Select Styles */
.light-select {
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

.light-select:focus {
  outline: none;
  border-color: #667eea;
  background-color: white;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  transform: translateY(-1px);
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
  .light-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .light-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .card-header h3 {
    font-size: 1.2rem;
  }

  .card-body {
    padding: 20px;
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
  .light-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>