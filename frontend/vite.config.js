import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'


export default defineConfig(({ command }) => ({

  plugins: [
    react(),
    tailwindcss(),
  ],

  base: command === 'build' ? '/static/' : '/',

  server: {

    host: '127.0.0.1',

    port: 5173,

    strictPort: true,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/media': 'http://127.0.0.1:8000',
      '/private-media': 'http://127.0.0.1:8000',
    },

  },

}))