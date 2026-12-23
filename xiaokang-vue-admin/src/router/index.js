import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  { path: '/login',    component: () => import('../views/Login.vue') },
  { path: '/',         redirect: '/dashboard' },
  { path: '/dashboard',component: () => import('../views/Dashboard.vue') },
  { path: '/devices',  component: () => import('../views/DeviceManage.vue') },
  { path: '/alerts',   component: () => import('../views/AlertHistory.vue') }
]

const router = createRouter({ history: createWebHashHistory(), routes })

router.beforeEach((to, from, next) => {
  if (to.path !== '/login' && !localStorage.getItem('token')) next('/login')
  else next()
})

export default router