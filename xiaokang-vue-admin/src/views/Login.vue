<template>
  <div class="login-wrap">
    <div class="login-card">
      <h2>🏠 小康助手</h2>
      <p class="sub">家庭健康守护 · 智能告警</p>
      <el-input v-model="phone" placeholder="请输入手机号" size="large" />
      <el-button type="primary" size="large" :loading="loading"
                 style="width:100%;margin-top:18px" @click="doLogin">
        登录 / 注册
      </el-button>
      <p class="tip">未注册的手机号将自动创建账号</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import request from '../api/request'
import { useUserStore } from '../store/user'

const phone = ref('')
const loading = ref(false)
const router = useRouter()
const store = useUserStore()

async function doLogin() {
  if (!/^\d{6,}$/.test(phone.value)) return ElMessage.warning('请输入合法手机号')
  loading.value = true
  try {
    // 先尝试登录，如用户不存在则注册
    try {
      const r = await request.post('/api/user/login', { phone: phone.value })
      store.setUser(r); ElMessage.success('登录成功')
    } catch (e) {
      await request.post('/api/user/register', { phone: phone.value })
      const r = await request.post('/api/user/login', { phone: phone.value })
      store.setUser(r); ElMessage.success('注册并登录成功')
    }
    router.push('/dashboard')
  } finally { loading.value = false }
}
</script>

<style scoped>
.login-wrap { height:100vh; display:flex; align-items:center;
  justify-content:center; background:linear-gradient(135deg,#667eea,#764ba2); }
.login-card { width:360px; padding:40px 34px; background:#fff;
  border-radius:14px; box-shadow:0 12px 40px rgba(0,0,0,.2); text-align:center;}
.login-card h2 { margin:0 0 6px; color:#2c3e50;}
.sub { color:#888; font-size:13px; margin-bottom:28px;}
.tip { color:#aaa; font-size:12px; margin-top:14px;}
</style>