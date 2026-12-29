import { formats } from "./formats.js";

describe("TASK-003 AC-006 digest format outputs", () => {
  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-006
   * Verifies date-only values keep their calendar day and match the digest examples.
   */
  test("AC-006 formats the exact date-only digest examples", () => {
    expect(formats.date("2026-01-04")).toBe("Jan 4, 2026");
    expect(formats.date("2027-01-04")).toBe("Jan 4, 2027");
  });

  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-006
   * Verifies date-time and quarterly period outputs match the digest examples.
   */
  test("AC-006 formats the exact date-time and period digest examples", () => {
    expect(formats.dateTime(1799055000000)).toBe("Jan 4, 4:30 AM EST");
    expect(formats.period([2027, 1])).toBe("Q1 2027");
  });
});
