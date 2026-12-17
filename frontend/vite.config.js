import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

// Shared data (villages, advice) lives in the backend so there is one source of truth.
const backendData = fileURLToPath(new URL("../backend/src/shared/data", import.meta.url));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@data": backendData },
  },
  server: {
    fs: { allow: [".", backendData] },
  },
});
