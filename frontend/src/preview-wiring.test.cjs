const path = require("node:path");

const { readPreviewWiring } = require("./preview-wiring.cjs");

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
    const { packageJson, viteConfig, entry } = readPreviewWiring(root);

    expect(packageJson.scripts.dev).toContain("vite --host 0.0.0.0");
    expect(viteConfig).toContain('"/api"');
    expect(viteConfig).toContain("backendTarget");
    expect(entry).toContain('fetch("/api/health")');
  });
});
