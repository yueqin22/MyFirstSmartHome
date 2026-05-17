<template>
  <div class="container">
    <h2>MQTT 温度监控</h2>
    <canvas id="temperatureChart" width="400" height="200"></canvas>
    <div>当前温度：{{ latestTemperature }} °C</div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import mqtt from 'mqtt';
import Chart from 'chart.js/auto';
const latestTemperature = ref('无');
const chart = ref(null);
const temperatureData = ref([]);
const timeLabels = ref([]);

const initMQTT = () => {
  const client = mqtt.connect('ws://localhost:9002');

  client.on('connect', () => {
    console.log('MQTT 连接成功');
    client.subscribe('aircon/sensor/temperature');
  });

  client.on('message', (topic, payload) => {
    const data = JSON.parse(payload.toString());
    latestTemperature.value = data.value;

    // 更新图表数据
    if (temperatureData.value.length >= 20) {
      temperatureData.value.shift();
      timeLabels.value.shift();
    }

    temperatureData.value.push(data.value);
    timeLabels.value.push(new Date(data.timestamp).toLocaleTimeString());

    if (chart.value) {
      chart.value.data.labels = [...timeLabels.value];
      chart.value.data.datasets[0].data = [...temperatureData.value];
      chart.value.update();
    }
  });

  client.on('error', (err) => console.error('MQTT 错误:', err));
  client.on('close', () => console.log('MQTT 连接已关闭'));
};

const createChart = () => {
  const ctx = document.getElementById('temperatureChart').getContext('2d');
  chart.value = new Chart(ctx, {
    type: 'line',
    data: {
      labels: [],
      datasets: [{
        label: 'Temperature (°C)',
        data: [],
        borderColor: '#4BC0C0',
        fill: false
      }]
    },
    options: { responsive: true, maintainAspectRatio: false }
  });
};

onMounted(() => {
  createChart();
  initMQTT();
});

onUnmounted(() => { if (chart.value) chart.value.destroy(); });
</script>

<style scoped>
.container { max-width: 600px; margin: auto; padding: 20px; }
canvas { background-color: white; }
</style>

