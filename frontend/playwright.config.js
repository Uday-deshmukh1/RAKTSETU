import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests', workers: 1, timeout: 45000,
  use: { baseURL: 'http://localhost:5173', headless: true },
  webServer: [
    { command: 'python ../backend/tests/serve_browser.py', url: 'http://127.0.0.1:8000/health', timeout: 60000, reuseExistingServer: false },
    { command: 'npm run dev -- --host localhost --port 5173 --strictPort', url: 'http://localhost:5173', timeout: 60000, reuseExistingServer: false }
  ]
});
