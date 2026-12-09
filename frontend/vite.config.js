import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // The backend only accepts requests from http://localhost:5173 (see
    // ALLOWED_ORIGINS in backend/app/config.py). If port 5173 were busy, Vite
    // would quietly move to 5174 and every request would be blocked by CORS
    // with a confusing error. strictPort makes Vite stop with a clear message
    // instead.
    strictPort: true,
  },
});
