import react from "@vitejs/plugin-react";
import tsconfigPaths from "vite-tsconfig-paths";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tsconfigPaths()],
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
    coverage: {
      provider: "v8",
      reporter: ["text", "html", "lcov"],
      reportsDirectory: "./coverage",
      exclude: [
        "node_modules/**",
        "src/test/**",
        "*.config.*",
        "**/*.d.ts",
        "**/*.config.ts",
      ],
    },
    // Speed up tests with pool
    pool: "forks",
    poolOptions: {
      forks: {
        singleFork: true,
      },
    },
    // Test timeouts
    testTimeout: 30_000,
    hookTimeout: 30_000,
  },
  resolve: {
    alias: {
      "@": "/src",
      "@rcn/shared": "/../../packages/shared/src",
      "@rcn/agents": "/../../packages/agents/src",
      "@rcn/ui": "/../../packages/ui/src",
    },
  },
});
