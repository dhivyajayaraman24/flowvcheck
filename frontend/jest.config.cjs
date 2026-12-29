module.exports = {
  collectCoverageFrom: ["src/lib/**/*.js", "!src/**/*.test.{cjs,js,jsx}"],
  coveragePathIgnorePatterns: ["/node_modules/"],
  setupFilesAfterEnv: ["<rootDir>/jest.setup.js"],
  testEnvironment: "jsdom",
  testMatch: ["<rootDir>/src/**/*.test.{js,jsx}"],
  transform: {
    "^.+\\.[cm]?[jt]sx?$": "babel-jest"
  }
};
