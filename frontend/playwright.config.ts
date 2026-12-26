import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  timeout: 60000,
  workers: 1,
  use: {
    baseURL: process.env.TEST_SITE || "http://localhost:5173",
    channel: process.platform === "win32" ? "msedge" : undefined,
    trace: "off",
    screenshot: "off",
  },
});
