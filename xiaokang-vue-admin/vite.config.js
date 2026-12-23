import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  base: './',             // 打包到 COS 时使用相对路径
  server: { port: 5173 }
})