const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");

describe("TASK-001 AC-001 preview wiring", () => {
  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-001
   * acceptance_criterion: AC-001
   * Verifies frontend npm dev keeps /api/health relative and proxies /api requests to the preview backend.
   */
  test("React dev origin exposes the relative Django health route through the Vite proxy", () => {
    const packageJson = JSON.parse(fs.readFileSync(path.join(root, "package.json"), "utf8"));
    const viteConfig = fs.readFileSync(path.join(root, "vite.config.js"), "utf8");
    const entry = fs.readFileSync(path.join(root, "src", "main.jsx"), "utf8");

    expect(packageJson.scripts.dev).toContain("vite --host 0.0.0.0");
    expect(viteConfig).toContain('"/api"');
    expect(viteConfig).toContain("backendTarget");
    expect(entry).toContain('fetch("/api/health")');
  });
});
