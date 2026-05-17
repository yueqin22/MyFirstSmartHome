<template>
  <div class="curtain-page">
    <div class="container">
      <h2 class="text-center mb-8">
        <span class="curtain-icon">🎭</span>
        Curtain Control
      </h2>
      
      <div class="curtain-layout">
        <!-- 第一行：窗帘状态可视化 -->
        <div class="row">
          <div class="curtain-card curtain-visual-card">
            <div class="card-header">
              <h3>Curtain Status</h3>
            </div>
            <div class="card-body">
              <div class="curtain-visualization">
                <!-- 窗帘轨道 -->
                <div class="absolute top-4 left-0 w-full h-1 bg-gray-400"></div>
                
                <!-- 左侧窗帘 -->
                <div 
                  class="absolute top-0 left-0 h-full w-1/2 bg-blue-400 transition-all duration-300"
                  :style="{ transform: 'translateX(' + (curtainStatus === 'closing' ? (position / 100) * 50 : 0) + '%)' }"
                ></div>
                
                <!-- 右侧窗帘 -->
                <div 
                  class="absolute top-0 right-0 h-full w-1/2 bg-blue-400 transition-all duration-300"
                  :style="{ transform: 'translateX(-' + (curtainStatus === 'closing' ? (position / 100) * 50 : 0) + '%)' }"
                ></div>
                
                <!-- 状态文本 -->
                <div class="absolute inset-0 flex items-center justify-center text-white font-bold text-2xl">
                  {{ curtainStatusText }}
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 第二行：控制按钮 -->
        <div class="row">
          <div class="curtain-card control-buttons-card">
            <div class="card-header">
              <h3>Control</h3>
            </div>
            <div class="card-body">
              <div class="button-grid">
                <button 
                  class="control-btn open-btn" 
                  @click="openCurtain" 
                  :disabled="curtainStatus === 'opening'"
                >
                  <i class="fa fa-arrow-right mr-2"></i> OPEN
                </button>
                <button 
                  class="control-btn stop-btn" 
                  @click="pauseCurtain" 
                  :disabled="curtainStatus === 'paused'"
                >
                  <i class="fa fa-pause mr-2"></i> STOP
                </button>
                <button 
                  class="control-btn close-btn" 
                  @click="closeCurtain" 
                  :disabled="curtainStatus === 'closing'"
                >
                  <i class="fa fa-arrow-left mr-2"></i> CLOSE
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 第三行：状态信息 -->
        <div class="row">
          <div class="curtain-card position-card">
            <div class="card-header">
              <h3>Current Position</h3>
            </div>
            <div class="card-body">
              <div class="position-info">
                <div class="position-value">{{ position }}%</div>
                <div class="mt-4">
                  <div class="progress">
                    <div
                      class="progress-bar"
                      role="progressbar"
                      :style="{ width: position + '%' }"
                      :aria-valuenow="position"
                      aria-valuemin="0"
                      aria-valuemax="100"
                    >
                      {{ position }}%
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import axios from 'axios';

export default {
  name: 'Curtain',
  setup() {
    const curtainStatus = ref('paused');
    const position = ref(0);
    let animationInterval = null;

    const fetchCurtainState = async () => {
      try {
        const response = await axios.get('http://localhost:5000/api/states');
        const data = response.data.curtain;
        position.value = data.position;
        curtainStatus.value = data.status;
      } catch (error) {
        console.error('Failed to fetch curtain state:', error);
      }
    };

    const updateCurtainState = async () => {
      try {
        await axios.post('http://localhost:5000/api/states/curtain', {
          position: position.value,
          status: curtainStatus.value
        });
      } catch (error) {
        console.error('Failed to update curtain state:', error);
      }
    };

    const curtainStatusText = computed(() => {
      switch(curtainStatus.value) {
        case 'opening': return 'OPENING';
        case 'closing': return 'CLOSING';
        default: return 'STOPPED';
      }
    });

    const openCurtain = () => {
      stopAnimation();
      curtainStatus.value = 'opening';
      startAnimation(1);
      updateCurtainState();
    };

    const closeCurtain = () => {
      stopAnimation();
      curtainStatus.value = 'closing';
      startAnimation(-1);
      updateCurtainState();
    };

    const pauseCurtain = () => {
      stopAnimation();
      curtainStatus.value = 'paused';
      updateCurtainState();
    };

    const startAnimation = (direction) => {
      animationInterval = setInterval(() => {
        position.value += direction * 2;

        if (position.value >= 100) {
          position.value = 100;
          pauseCurtain();
        } else if (position.value <= 0) {
          position.value = 0;
          pauseCurtain();
        }

        updateCurtainState();
      }, 100);
    };

    const stopAnimation = () => {
      if (animationInterval) {
        clearInterval(animationInterval);
        animationInterval = null;
      }
    };

    onMounted(() => {
      fetchCurtainState();
      return () => {
        stopAnimation();
      };
    });
    
    return {
      curtainStatus,
      position,
      curtainStatusText,
      openCurtain,
      closeCurtain,
      pauseCurtain
    };
  }
};
</script>

<style scoped>
/* 全局样式 */
.curtain-page {
  min-height: 100vh;
  padding: 2px 15px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 20px;
}

.curtain-icon {
  font-size: 1.5rem;
  margin-right: 10px;
  vertical-align: middle;
}

h2 {
  font-size: 2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 2rem;
  text-align: center;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* 布局 */
.curtain-layout {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 30px;
}

.curtain-layout .row {
  display: flex;
  gap: 16px;
  width: 100%;
}

/* 卡片样式 */
.curtain-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(102, 126, 234, 0.1);
  width: 100%;
}

.curtain-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.2);
}

.card-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 16px;
  text-align: center;
  border-bottom: none;
}

.card-header h3 {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.card-body {
  padding: 20px;
  min-height: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 窗帘可视化 */
.curtain-visualization {
  width: 100%;
  height: 150px;
  position: relative;
  background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
  border-radius: 8px;
  overflow: hidden;
}

/* 按钮网格 */
.button-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  width: 100%;
}

/* 控制按钮 */
.control-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: none;
  padding: 12px 18px;
  font-size: 1rem;
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  cursor: pointer;
}

.control-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
}

.control-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.open-btn {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.stop-btn {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.close-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

/* 位置信息 */
.position-info {
  text-align: center;
  width: 100%;
}

.position-value {
  font-size: 2rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 12px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* 进度条 */
.progress {
  height: 20px;
  border-radius: 10px;
  overflow: hidden;
  background-color: #e9ecef;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1);
}

.progress-bar {
  height: 100%;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  transition: width 0.3s ease;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 绝对定位 */
.absolute {
  position: absolute;
}

.top-4 {
  top: 1rem;
}

.left-0 {
  left: 0;
}

.w-full {
  width: 100%;
}

.h-1 {
  height: 0.25rem;
}

.top-0 {
  top: 0;
}

.left-0 {
  left: 0;
}

.h-full {
  height: 100%;
}

.w-1\/2 {
  width: 50%;
}

.transition-all {
  transition: all 0.3s ease;
}

.duration-300 {
  transition-duration: 300ms;
}

.right-0 {
  right: 0;
}

.inset-0 {
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
}

.flex {
  display: flex;
}

.items-center {
  align-items: center;
}

.justify-center {
  justify-content: center;
}

.text-white {
  color: white;
}

.font-bold {
  font-weight: 700;
}

.text-2xl {
  font-size: 1.5rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .curtain-page {
    padding: 20px 16px;
  }

  h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
  }

  .curtain-layout .row {
    flex-direction: column;
  }

  .card-header h3 {
    font-size: 1.2rem;
  }

  .card-body {
    padding: 20px;
  }

  .curtain-visualization {
    height: 160px;
  }

  .button-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .control-btn {
    padding: 14px 20px;
    font-size: 1rem;
  }

  .position-value {
    font-size: 2rem;
  }
}
</style>