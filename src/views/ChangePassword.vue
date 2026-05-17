<template>
  <div class="change-password-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="password-icon">🔐</span>
        Change Password
      </h2>

      <!-- 表单卡片 -->
      <div class="password-card">
        <div class="card-header">
          <h3>Password Settings</h3>
        </div>
        <div class="card-body">
          <form @submit.prevent="submitForm">
            <div class="form-group">
              <label for="oldPassword" class="form-label">Old Password:</label>
              <input 
                type="password" 
                id="oldPassword" 
                v-model="oldPassword"
                class="form-control" 
                required
              />
            </div>
            <div class="form-group">
              <label for="newPassword" class="form-label">New Password:</label>
              <input 
                type="password" 
                id="newPassword" 
                v-model="newPassword"
                class="form-control" 
                required
              />
            </div>
            <div class="form-group">
              <label for="confirmPassword" class="form-label">Confirm Password:</label>
              <input 
                type="password" 
                id="confirmPassword" 
                v-model="confirmPassword"
                class="form-control" 
                required
              />
            </div>
            <button 
              type="submit" 
              class="set-settings-btn" 
              :disabled="isLoading"
            >
              <span class="btn-icon">⚙️</span>
              {{ isLoading ? 'Submitting...' : 'Submit' }}
            </button>
          </form>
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
            <p>Password changed successfully!</p>
          </div>
          <div class="modal-footer">
            <button class="modal-btn cancel" @click="closeModal">Cancel</button>
            <button class="modal-btn home" @click="goToHome">Back to Home</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue';

export default {
  name: 'ChangePassword',
  setup() {
    const oldPassword = ref('');
    const newPassword = ref('');
    const confirmPassword = ref('');
    const isLoading = ref(false);
    const showSuccessModal = ref(false);

    const submitForm = async () => {
      if (newPassword.value !== confirmPassword.value) {
        alert('New password and confirm password do not match');
        return;
      }

      isLoading.value = true;
      try {
        // 模拟API调用
        await new Promise(resolve => setTimeout(resolve, 1000));
        // 显示成功弹窗
        showSuccessModal.value = true;
      } catch (error) {
        console.error('Failed to change password:', error);
        alert('Failed to change password. Please try again.');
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

    return {
      oldPassword,
      newPassword,
      confirmPassword,
      isLoading,
      showSuccessModal,
      submitForm,
      closeModal,
      goToHome
    };
  }
}
</script>

<style scoped>
/* 全局样式 */
.change-password-page {
  min-height: 100vh;
  padding: 2px 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.container {
  max-width: 600px;
  margin: 0 auto;
  padding-top: 20px;
}

.password-icon {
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

/* 卡片样式 */
.password-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.password-card:hover {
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
  padding: 30px;
}

/* 表单样式 */
.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-size: 1rem;
  font-weight: 600;
  color: #2c3e50;
}

.form-control {
  width: 100%;
  padding: 12px 16px;
  font-size: 1rem;
  line-height: 1.5;
  color: #495057;
  background-color: #fff;
  background-clip: padding-box;
  border: 1px solid #ced4da;
  border-radius: 12px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.form-control:focus {
  border-color: #667eea;
  outline: none;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2);
}

/* 提交按钮 */
.set-settings-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 18px 36px;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  width: 100%;
  margin-top: 20px;
}

.set-settings-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(102, 126, 234, 0.3);
}

.set-settings-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.btn-icon {
  font-size: 1.2rem;
}

/* 模态框样式 */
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
}

.modal-content {
  background: white;
  border-radius: 20px;
  width: 90%;
  max-width: 500px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
  overflow: hidden;
  animation: modalFadeIn 0.3s ease;
}

@keyframes modalFadeIn {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px;
  border-bottom: 1px solid #e9ecef;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 600;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: white;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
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
  margin-bottom: 16px;
}

.modal-body p {
  font-size: 1.1rem;
  color: #2c3e50;
  margin: 0;
}

.modal-footer {
  display: flex;
  gap: 12px;
  justify-content: center;
  padding: 24px;
  border-top: 1px solid #e9ecef;
  background-color: #f8f9fa;
}

.modal-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 120px;
}

.modal-btn.cancel {
  background-color: #e9ecef;
  color: #495057;
}

.modal-btn.cancel:hover {
  background-color: #dee2e6;
  transform: translateY(-2px);
}

.modal-btn.home {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.modal-btn.home:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .change-password-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .card-header h3 {
    font-size: 1.2rem;
  }

  .card-body {
    padding: 20px;
  }

  .form-control {
    padding: 10px 14px;
  }

  .set-settings-btn {
    padding: 16px 32px;
    font-size: 1rem;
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
  }
}
</style>