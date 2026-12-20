<template>
  <div>
    <h2 class="page-title">📊 首页仪表盘</h2>

    <el-row :gutter="16">
      <el-col :span="8" v-for="d in devices" :key="d.device_id">
        <div class="dev-card" @click="selectDevice(d)">
          <div class="dev-title">{{ d.device_name || d.device_id }}</div>
          <div class="dev-id">{{ d.device_id }}</div>
          <div class="metrics" v-if="d.latest">
            <div class="m temp">
              <div class="v">{{ d.latest.temperature }}°C</div><div class="l">温度</div>
            </div>
            <div class="m light">
              <div class="v">{{ d.latest.light }}</div><div class="l">光照</div>
            </div>
            <div class="m hr">
              <div class="v">{{ d.latest.heart_rate }}</div><div class="l">心跳</div>
            </div>
            <div class="m fire" :class="{bad: d.latest.fire}">
              <div class="v">{{ d.latest.fire ? '火警' : '正常' }}</div><div class="l">火灾</div>
            </div>
            <div class="m fall" :class="{bad: d.latest.fall}">
              <div class="v">{{ d.latest.fall ? '跌倒' : '正常' }}</div><div class="l">摔倒</div>
            </div>
          </div>
          <div v-else class="empty">暂无数据</div>
        </div>
      </el-col>
    </el-row>

    <el-card v-if="current" style="margin-top:20px">
      <template #header>
        <b>{{ current.device_name }} · 历史曲线</b>
        <el-button style="float:right" size="small" @click="loadHistory">刷新</el-button>
      </template>
      <div ref="chartRef" style="width:100%;height:340px"></div>
    </el-card>

    <el-card v-if="current" style="margin-top:20px">
      <template #header><b>{{ current.device_name }} · 历史图片</b></template>
      <div class="gallery">
        <el-image v-for="p in photos" :key="p.id"
                  :src="BASE_URL + p.pic_url"
                  :preview-src-list="[BASE_URL + p.pic_url]"
                  fit="cover" class="thumb" />
        <div v-if="!photos.length" class="empty">暂无图片</div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import request, { BASE_URL } from '../api/request'

const devices = ref([])
const current = ref(null)
const photos  = ref([])
const chartRef = ref(null)
let chart = null
let timer = null

async function loadDevices() {
  devices.value = await request.get('/api/user/devices')
}

async function selectDevice(d) {
  current.value = d
  await loadHistory()
  await loadPhotos()
}

async function loadHistory() {
  if (!current.value) return
  const data = await request.get('/api/sensor/history', {
    params: { device_id: current.value.device_id, limit: 60 }
  })
  await nextTick()
  if (!chart) chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['温度','光照','心跳','火灾','摔倒'] },
    grid: { left: 50, right: 30, top: 40, bottom: 40 },
    xAxis: { type: 'category', data: data.map(d => d.report_time.slice(11,19)) },
    yAxis: { type: 'value' },
    series: [
      { name:'温度', type:'line', smooth:true, data:data.map(d=>d.temperature),
        itemStyle:{color:'#f56c6c'} },
      { name:'光照', type:'line', smooth:true, data:data.map(d=>d.light),
        itemStyle:{color:'#e6a23c'} },
      { name:'心跳', type:'line', smooth:true, data:data.map(d=>d.heart_rate),
        itemStyle:{color:'#67c23a'} },
      { name:'火灾', type:'line', step:'end', data:data.map(d=>d.fire),
        itemStyle:{color:'#ff4d4f'} },
      { name:'摔倒', type:'line', step:'end', data:data.map(d=>d.fall),
        itemStyle:{color:'#9c27b0'} }
    ]
  })
}

async function loadPhotos() {
  photos.value = await request.get('/api/photo/list', {
    params: { device_id: current.value.device_id }
  })
}

onMounted(async () => {
  await loadDevices()
  if (devices.value.length) selectDevice(devices.value[0])
  timer = setInterval(async () => {
    await loadDevices()
    if (current.value) {
      const d = devices.value.find(x => x.device_id === current.value.device_id)
      if (d) current.value = d
    }
  }, 5000)
})

onUnmounted(() => { clearInterval(timer); chart?.dispose() })
</script>

<style scoped>
.page-title { color:#2c3e50; margin:0 0 18px; }
.dev-card { background:#fff; border-radius:12px; padding:18px;
  margin-bottom:16px; cursor:pointer;
  box-shadow:0 2px 12px rgba(0,0,0,.06); transition:.2s;}
.dev-card:hover { transform:translateY(-2px); box-shadow:0 8px 20px rgba(0,0,0,.1);}
.dev-title { font-size:16px; font-weight:600; color:#2c3e50;}
.dev-id { font-size:12px; color:#aaa; margin:4px 0 12px;}
.metrics { display:flex; justify-content:space-between;}
.m { text-align:center; flex:1;}
.m .v { font-size:15px; font-weight:700; }
.m .l { font-size:11px; color:#888; margin-top:2px;}
.temp .v { color:#f56c6c;}
.light .v{ color:#e6a23c;}
.hr .v   { color:#67c23a;}
.fire .v { color:#909399;}
.fire.bad .v { color:#ff4d4f;}
.fall .v { color:#909399;}
.fall.bad .v { color:#9c27b0;}
.empty { color:#bbb; font-size:13px;}
.gallery { display:flex; flex-wrap:wrap; gap:10px;}
.thumb { width:130px; height:100px; border-radius:8px;}
</style>