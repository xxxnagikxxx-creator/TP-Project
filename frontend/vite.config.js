import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig(({ mode }) => {
  const { APP_PORT = 8000 } = loadEnv(mode, '..', 'APP_')
  return {
    plugins: [vue()],
    server: {
      proxy: {
        '/api': {
          target: 'http://127.0.0.1:' + APP_PORT,
          rewrite: path => path.replace(/^\/api/, ''),
        },
      },
    },
  }
})
