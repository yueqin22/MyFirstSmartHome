<template>
  <div class="help-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="help-icon">❓</span>
        Help & Support
      </h2>
      
      <div class="help-grid">
        <!-- 系统使用指南 -->
        <div class="help-card">
          <div class="card-header">
            <h3>System Guide</h3>
          </div>
          <div class="card-body">
            <ul class="help-list">
              <li><i class="fa fa-check-circle"></i> Home: Overview of all smart devices</li>
              <li><i class="fa fa-check-circle"></i> Light Control: Adjust lights and color temperature</li>
              <li><i class="fa fa-check-circle"></i> Air Conditioner: Control temperature and mode</li>
              <li><i class="fa fa-check-circle"></i> Door Lock: Manage door security</li>
              <li><i class="fa fa-check-circle"></i> Curtain: Control curtain position</li>
            </ul>
          </div>
        </div>

        <!-- 常见问题 -->
        <div class="help-card">
          <div class="card-header">
            <h3>Frequently Asked Questions</h3>
          </div>
          <div class="card-body">
            <div class="faq-item">
              <h4>How to reset my password?</h4>
              <p>Go to Change Password page and follow the instructions.</p>
            </div>
            <div class="faq-item">
              <h4>Why is my device not responding?</h4>
              <p>Check if the device is connected to the network and try refreshing the page.</p>
            </div>
            <div class="faq-item">
              <h4>How to add new devices?</h4>
              <p>Contact your system administrator to add new devices.</p>
            </div>
          </div>
        </div>

        <!-- 联系信息 -->
        <div class="help-card">
          <div class="card-header">
            <h3>Contact Information</h3>
          </div>
          <div class="card-body">
            <div class="contact-info">
              <p><i class="fa fa-envelope"></i> <strong>Email:</strong> pans14@coventry.ac.uk</p>
              <p><i class="fa fa-phone"></i> <strong>Phone:</strong> +44 123 456 7890</p>
              <p><i class="fa fa-map-marker"></i> <strong>Address:</strong> Coventry University, UK</p>
            </div>
          </div>
        </div>

        <!-- 系统状态 -->
        <div class="help-card">
          <div class="card-header">
            <h3>System Status</h3>
          </div>
          <div class="card-body">
            <div class="status-item">
              <span class="status-label">Server:</span>
              <span class="status-value online">Online</span>
            </div>
            <div class="status-item">
              <span class="status-label">API Service:</span>
              <span class="status-value online">Online</span>
            </div>
            <div class="status-item">
              <span class="status-label">MQTT Broker:</span>
              <span class="status-value online">Online</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Help'
}
</script>

<style scoped>
/* 全局样式 */
.help-page {
  min-height: 100vh;
  padding: 2px 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 20px;
}

.help-icon {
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

/* 布局 */
.help-grid {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 40px;
}

/* 卡片样式 */
.help-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.help-card:hover {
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
  min-height: 200px;
}

/* 帮助列表 */
.help-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.help-list li {
  padding: 8px 0;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1rem;
  color: #495057;
}

.help-list li i {
  color: #667eea;
  font-size: 1.2rem;
}

/* 常见问题 */
.faq-item {
  margin-bottom: 16px;
}

.faq-item h4 {
  margin: 0 0 8px 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #2c3e50;
}

.faq-item p {
  margin: 0;
  font-size: 0.95rem;
  color: #6c757d;
  line-height: 1.5;
}

/* 联系信息 */
.contact-info p {
  margin: 12px 0;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1rem;
  color: #495057;
}

.contact-info i {
  color: #667eea;
  font-size: 1.2rem;
  width: 20px;
}

/* 系统状态 */
.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #e9ecef;
}

.status-item:last-child {
  border-bottom: none;
}

.status-label {
  font-size: 1rem;
  font-weight: 500;
  color: #495057;
}

.status-value {
  font-size: 1rem;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 12px;
  text-align: center;
}

.status-value.online {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.status-value.offline {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .help-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .help-grid {
    gap: 16px;
  }

  .card-header h3 {
    font-size: 1.2rem;
  }

  .card-body {
    padding: 20px;
    min-height: 180px;
  }

  .help-list li {
    font-size: 0.95rem;
  }

  .faq-item h4 {
    font-size: 1rem;
  }

  .faq-item p {
    font-size: 0.9rem;
  }

  .contact-info p {
    font-size: 0.95rem;
  }
}
</style>