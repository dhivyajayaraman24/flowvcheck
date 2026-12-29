module.exports = {
  collectCoverageFrom: ["src/**/*.cjs", "!src/**/*.test.cjs"],
  coveragePathIgnorePatterns: ["/node_modules/"],
  testEnvironment: "node",
  testMatch: ["<rootDir>/src/**/*.test.cjs"]
};
