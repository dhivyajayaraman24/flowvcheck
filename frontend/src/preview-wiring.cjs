// Reads preview wiring files so Jest coverage includes an exercised source module.
const fs = require("node:fs");
const path = require("node:path");

function readPreviewWiring(root) {
  return {
    packageJson: JSON.parse(fs.readFileSync(path.join(root, "package.json"), "utf8")),
    viteConfig: fs.readFileSync(path.join(root, "vite.config.js"), "utf8"),
    entry: fs.readFileSync(path.join(root, "src", "main.jsx"), "utf8")
  };
}

module.exports = { readPreviewWiring };
