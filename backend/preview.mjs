import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const managePath = join(here, "manage.py");
const port = process.env.PORT || process.env.BACKEND_PORT || "8000";
const host = process.env.BACKEND_HOST || "0.0.0.0";
const python = process.env.PYTHON || (existsSync(join(here, ".venv", "bin", "python")) ? join(here, ".venv", "bin", "python") : "python");

const child = spawn(
  python,
  [managePath, "runserver", `${host}:${port}`],
  {
    cwd: here,
    env: {
      ...process.env,
      DJANGO_SETTINGS_MODULE: process.env.DJANGO_SETTINGS_MODULE || "config.settings"
    },
    stdio: "inherit"
  }
);

const forwardSignal = (signal) => {
  if (!child.killed) {
    child.kill(signal);
  }
};

process.on("SIGINT", () => forwardSignal("SIGINT"));
process.on("SIGTERM", () => forwardSignal("SIGTERM"));

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
    return;
  }
  process.exit(code ?? 0);
});

child.on("error", (error) => {
  console.error(JSON.stringify({ level: "error", message: "django_preview_start_failed", reason: error.message }));
  process.exit(1);
});

