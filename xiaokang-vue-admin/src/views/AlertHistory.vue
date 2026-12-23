<template>
  <div>
    <h2 class="page-title">🔔 告警历史</h2>

    <el-card>
      <el-table :data="list" stripe>
        <el-table-column prop="alert_time"  label="时间"    width="180" />
        <el-table-column prop="device_name" label="设备"    width="180" />
        <el-table-column prop="device_id"   label="设备 ID" width="200" />
        <el-table-column prop="msg"         label="告警内容" />
        <el-table-column label="照片" width="120">
          <template #default="{ row }">
            <el-image v-if="row.pic_url" :src="BASE_URL + row.pic_url"
                      :preview-src-list="[BASE_URL + row.pic_url]"
                      fit="cover" style="width:70px;height:50px;border-radius:6px" />
            <span v-else style="color:#bbb">—</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request, { BASE_URL } from '../api/request'

const list = ref([])
onMounted(async () => {
  list.value = await request.get('/api/alert/list', { params: { limit: 100 } })
})
</script>

<style scoped>
.page-title { color:#2c3e50; margin:0 0 18px; }
</style>