import { afterEach, describe, expect, jest, test } from "@jest/globals";

import { apiRequest } from "./api.js";

describe("TASK-003 AC-005 relative API client", () => {
  afterEach(() => {
    jest.restoreAllMocks();
  });

  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-005
   * Verifies browser API calls stay same-origin and relative under /api.
   */
  test("AC-005 rejects non-API paths before fetch is called", async () => {
    const fetchSpy = jest.spyOn(globalThis, "fetch");

    await expect(apiRequest("https://provider.example/status")).rejects.toThrow("Invalid API request path.");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-005
   * Verifies backend error details are not surfaced in the browser-visible message.
   */
  test("AC-005 surfaces a generic service error message", async () => {
    jest.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: false,
      status: 503,
      headers: new globalThis.Headers({ "content-type": "application/json" }),
      json: async () => ({ detail: "database host and internal trace" })
    });

    await expect(apiRequest("/api/v1/session")).rejects.toMatchObject({
      message: "Service request failed.",
      status: 503
    });
  });
});
