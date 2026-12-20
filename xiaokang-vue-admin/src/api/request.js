import axios from 'axios'

// ⚠️ 部署时改成你的腾讯云后端地址
export const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'


const request = axios.create({ baseURL: BASE_URL, timeout: 10000 })

// 请求拦截：自动带 token
request.interceptors.request.use(cfg => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

// 响应拦截：统一处理 { code, msg, data }
request.interceptors.response.use(res => {
  const { code, msg, data } = res.data
  if (code === 0) return data
  if (code === 401) {
    localStorage.removeItem('token')
    location.hash = '#/login'
  }
  return Promise.reject(new Error(msg))
})

export default request
