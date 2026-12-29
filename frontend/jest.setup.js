import "@testing-library/jest-dom";
import { jest } from "@jest/globals";

if (!globalThis.fetch) {
  Object.defineProperty(globalThis, "fetch", {
    configurable: true,
    value: jest.fn(),
    writable: true
  });
}
