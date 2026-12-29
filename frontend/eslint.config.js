export default [
  {
    ignores: ["coverage/**", "dist/**", "node_modules/**"]
  },
  {
    files: ["**/*.{cjs,js,jsx}"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      parserOptions: {
        ecmaFeatures: {
          jsx: true
        }
      },
      globals: {
        __dirname: "readonly",
        document: "readonly",
        describe: "readonly",
        expect: "readonly",
        fetch: "readonly",
        HTMLDialogElement: "readonly",
        module: "readonly",
        process: "readonly",
        require: "readonly",
        test: "readonly",
        window: "readonly"
      }
    },
    rules: {
      "no-undef": "error",
      "no-unused-vars": ["error", { "argsIgnorePattern": "^_" }]
    }
  }
];
