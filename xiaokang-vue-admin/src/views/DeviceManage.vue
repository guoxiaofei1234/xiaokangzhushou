<template>
  <div>
    <h2 class="page-title">📡 设备管理</h2>

    <el-card>
      <template #header><b>绑定新设备</b></template>
      <el-input v-model="newDeviceId" placeholder="输入设备 ID，例如 DEV_xxxx"
                style="width:340px" />
      <el-button type="primary" style="margin-left:10px" @click="bind">
        绑定设备
      </el-button>
    </el-card>

    <el-card style="margin-top:18px">
      <template #header><b>我的设备（{{ list.length }}）</b></template>
      <el-table :data="list" stripe>
        <el-table-column prop="device_name" label="设备名称" />
        <el-table-column prop="device_id"   label="设备 ID" />
        <el-table-column prop="create_time" label="注册时间" />
        <el-table-column label="操作" width="140">
          <template #default="{ row }">
            <el-popconfirm title="确认解绑？" @confirm="unbind(row.device_id)">
              <template #reference>
                <el-button size="small" type="danger">解绑</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../api/request'

const list = ref([])
const newDeviceId = ref('')

async function load() { list.value = await request.get('/api/user/devices') }

async function bind() {
  if (!newDeviceId.value) return ElMessage.warning('请输入设备 ID')
  try {
    await request.post('/api/user/bind-device', { device_id: newDeviceId.value })
    ElMessage.success('绑定成功'); newDeviceId.value = ''; load()
  } catch (e) { ElMessage.error(e.message) }
}

async function unbind(id) {
  await request.post('/api/user/unbind-device', { device_id: id })
  ElMessage.success('已解绑'); load()
}

onMounted(load)
</script>

<style scoped>
.page-title { color:#2c3e50; margin:0 0 18px; }
</style>