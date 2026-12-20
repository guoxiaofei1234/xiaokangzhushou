<template>
  <el-container v-if="$route.path !== '/login'" style="height:100vh">
    <el-aside width="210px" style="background:#2c3e50">
      <div class="logo">🏠 小康助手</div>
      <el-menu :default-active="$route.path" router
               background-color="#2c3e50" text-color="#fff"
               active-text-color="#ffd04b">
        <el-menu-item index="/dashboard">📊 首页仪表盘</el-menu-item>
        <el-menu-item index="/devices">📡 设备管理</el-menu-item>
        <el-menu-item index="/alerts">🔔 告警历史</el-menu-item>
      </el-menu>
      <div class="logout" @click="logout">退出登录</div>
    </el-aside>
    <el-main style="background:#f4f7fb">
      <router-view />
    </el-main>
  </el-container>
  <router-view v-else />
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from './store/user'
const router = useRouter()
const store  = useUserStore()
function logout() { store.logout(); router.push('/login') }
</script>

<style>
.logo { color:#fff; padding:20px; font-size:18px; text-align:center;
        border-bottom:1px solid #3d5266;}
.logout { position:absolute; bottom:20px; width:210px; text-align:center;
          color:#aaa; cursor:pointer;}
.logout:hover { color:#ffd04b; }
</style>