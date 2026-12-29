import { afterEach, beforeEach, describe, expect, jest, test } from "@jest/globals";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";

import AppShell from "./AppShell.jsx";

function mockDialogMethods() {
  HTMLDialogElement.prototype.showModal = jest.fn(function showModal() {
    this.open = true;
  });
  HTMLDialogElement.prototype.close = jest.fn(function close() {
    this.open = false;
  });
}

function mockSessionFetch(capabilities = ["membership_records", "class_schedule"]) {
  jest.spyOn(globalThis, "fetch").mockImplementation(async (path) => {
    if (path === "/api/health") {
      return {
        ok: true,
        headers: new globalThis.Headers({ "content-type": "application/json" }),
        json: async () => ({ status: "ok" })
      };
    }

    if (path === "/api/v1/session") {
      return {
        ok: true,
        headers: new globalThis.Headers({ "content-type": "application/json" }),
        json: async () => ({
          authenticated: true,
          capabilities,
          roles: ["branch_manager"],
          scope: { branches: ["riverside"], allBranches: false },
          identity: { displayName: "Jordan Lee" }
        })
      };
    }

    throw new Error(`Unexpected request: ${path}`);
  });
}

describe("TASK-003 AC-005 shell behavior", () => {
  beforeEach(() => {
    mockDialogMethods();
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-005
   * Verifies dialog Close and Cancel controls dismiss through role/label interactions without committing an action.
   */
  test("AC-005 closes and cancels the dialog without committing", async () => {
    mockSessionFetch();

    render(<AppShell />);

    fireEvent.click(await screen.findByRole("button", { name: /class schedule/i }));
    fireEvent.click(screen.getByRole("button", { name: /publish class/i }));

    const openedDialog = await screen.findByRole("dialog", { name: /publish class/i });
    fireEvent.click(within(openedDialog).getByRole("button", { name: /close dialog/i }));
    expect(screen.queryByText("Action committed.")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /publish class/i }));
    const reopenedDialog = await screen.findByRole("dialog", { name: /publish class/i });
    fireEvent.click(within(reopenedDialog).getByRole("button", { name: /cancel/i }));

    await waitFor(() => {
      expect(screen.queryByText("Action committed.")).not.toBeInTheDocument();
    });
  });

  /**
   * feature_id: 80ae5780be1c4626a67d71b6c949a148
   * run_id: 80ae5780be1c4626a67d71b6c949a148
   * task_id: TASK-003
   * acceptance_criterion: AC-005
   * Verifies navigation is based on explicit released capabilities from the server session.
   */
  test("AC-005 renders the no-capabilities state when no capabilities are released", async () => {
    mockSessionFetch([]);

    render(<AppShell />);

    expect(await screen.findByText(/no released capabilities/i)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /membership records/i })).not.toBeInTheDocument();
  });
});
