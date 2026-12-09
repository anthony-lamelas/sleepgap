import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// `npm run dev` starts Vite here and the Python API (dev_server.py) on API_PORT; /api/chat is proxied to it.
const API_PORT = process.env.API_PORT || 8000;

export default defineConfig({
  plugins: [react()],
  server: {
    port: Number(process.env.PORT || 5173),
    proxy: { '/api/chat': `http://127.0.0.1:${API_PORT}` },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.js'],
  },
});
