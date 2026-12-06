// vite.config.js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: '/ai-agent-service/static/ai-assistant/',
  plugins: [react()],
  server: {
    proxy: {
      '/ai-agent-service/ai': {
        target: 'http://localhost:8080',
        changeOrigin: true,
        secure: false,
      }
    }
  },
  build:{
    cssCodeSplit: false,
    outDir:'C:/IGEN/java/frontend/services/ai-agent-service/src/main/webapp/resources/static/ai-assistant/assets',
    emptyOutDir:true,
    rollupOptions: {
      output: {
        entryFileNames: 'ai_assistant.js',
      },
      plugins: [
        {
          name: 'remove-non-js-assets',
          generateBundle(options, bundle) {
            // 4. Delete non-JS files (e.g. CSS, HTML) before writing to disk
            for (const fileName in bundle) {
              if (!fileName.endsWith('.js')) {
                delete bundle[fileName];
              }
            }
          },
        }
      ]
    }
  }
})

