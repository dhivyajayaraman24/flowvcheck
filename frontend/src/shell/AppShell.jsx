import { useEffect, useMemo, useState } from "react";

import { acceptInvitation, getHealth, getSession } from "../lib/api.js";
import { Button, Dialog, Empty, ErrorMessage, Icon, Notice, Table, Tag } from "../ui/index.jsx";

const ROLE_SURFACES = [
  {
    key: "management",
    roles: ["branch_manager", "all_branch_manager"],
    title: "Management Portal",
    eyebrow: "Management portal",
    items: [
      { key: "members", label: "Membership records", icon: "users", capability: "membership_records" },
      { key: "payments", label: "Renewal payments", icon: "card", capability: "renewal_payments" },
      { key: "schedule", label: "Class schedule", icon: "calendar", capability: "class_schedule" },
      { key: "attendance", label: "Class attendance", icon: "list", capability: "class_attendance" }
    ]
  },
  {
    key: "member",
    roles: ["member"],
    title: "Member Mobile App",
    eyebrow: "Member app",
    items: [
      { key: "membership", label: "Membership", icon: "card", capability: "member_membership" },
      { key: "classes", label: "Classes", icon: "calendar", capability: "member_classes" },
      { key: "member-check-in", label: "Check-in", icon: "qr", capability: "member_check_in" }
    ]
  },
  {
    key: "front-desk",
    roles: ["front_desk"],
    title: "Front-Desk/Trainer App",
    eyebrow: "Front desk",
    items: [
      { key: "desk-check-in", label: "Check-in", icon: "scan", capability: "front_desk_check_in" },
      { key: "gym-visits", label: "Gym visits", icon: "clock", capability: "gym_visits" },
      { key: "desk-rosters", label: "Class rosters", icon: "list", capability: "class_rosters" }
    ]
  },
  {
    key: "trainer",
    roles: ["trainer"],
    title: "Front-Desk/Trainer App",
    eyebrow: "Trainer",
    items: [{ key: "trainer-schedule", label: "My schedule", icon: "calendar", capability: "trainer_schedule" }]
  }
];

const DIALOG_CONTENT = {
  "edit-membership": {
    title: "Edit membership",
    body: "Update the current membership.",
    fields: [
      { id: "member-plan", label: "Current plan", type: "text" },
      { id: "member-expiry", label: "Expiry date", type: "date" }
    ],
    primary: "Save membership"
  },
  "publish-class": {
    title: "Publish class",
    body: "Prepare a scheduled class for publication.",
    fields: [
      { id: "class-name", label: "Class name", type: "text" },
      { id: "class-start", label: "Start time (UTC)", type: "datetime-local" },
      { id: "class-trainer", label: "Assigned trainer", type: "select", options: ["Maya Chen", "Leo Rivera"] },
      { id: "class-branch", label: "Branch", type: "select", options: ["Riverside"] },
      { id: "class-capacity", label: "Available places", type: "number" }
    ],
    primary: "Publish class"
  },
  "edit-class": {
    title: "Edit class",
    body: "Update the class time or assigned trainer.",
    fields: [
      { id: "class-start", label: "Start time (UTC)", type: "datetime-local" },
      { id: "class-trainer", label: "Assigned trainer", type: "select", options: ["Maya Chen", "Leo Rivera"] }
    ],
    primary: "Save schedule"
  },
  "correct-attendance": {
    title: "Correct attendance",
    body: "Correct attendance for a finalized roster.",
    fields: [{ id: "correction", label: "Attendance status", type: "select", options: ["Present", "No-show"] }],
    primary: "Save correction"
  },
  "book-class": {
    title: "Book class",
    body: "Reserve a spot and receive a confirmation by email.",
    fields: [],
    primary: "Confirm booking"
  },
  "cancel-booking": {
    title: "Cancel booking",
    body: "Cancel your reservation and release the spot for another member?",
    fields: [],
    primary: "Cancel booking"
  },
  "finalize-roster": {
    title: "Finalize roster",
    body: "Unmarked, non-canceled bookings will become no-shows.",
    fields: [],
    primary: "Finalize roster"
  }
};

const MEMBERS_COLUMNS = ["Member", "Branch", "Current plan", "Expires on", "Status", "Action"];

function capabilityAllowed(session, item) {
  return Array.isArray(session?.capabilities) && session.capabilities.includes(item.capability);
}

function surfaceForSession(session) {
  const roles = new Set(session?.roles ?? []);
  return ROLE_SURFACES.find((surface) => surface.roles.some((role) => roles.has(role))) ?? null;
}

function fieldControl(field) {
  const props = {
    className: "input",
    id: field.id,
    name: field.id,
    required: true
  };

  return (
    <div className="field" key={field.id}>
      <label htmlFor={field.id}>{field.label}</label>
      {field.type === "select" ? (
        <select {...props}>
          {field.options.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </select>
      ) : (
        <input {...props} type={field.type} />
      )}
    </div>
  );
}

function pageNote(session) {
  if (session?.scope?.allBranches) {
    return "All configured branches";
  }
  if (session?.scope?.branches?.length) {
    return "Assigned branch";
  }
  return "Session scope pending";
}

function ShellView({ item, surface, session, onOpenDialog }) {
  if (item.key === "members") {
    return (
      <section className="view" data-screen="members" aria-labelledby="view-title">
        <header className="page-head">
          <div>
            <div className="eyebrow">{surface.eyebrow}</div>
            <h1 id="view-title" tabIndex="-1">
              Membership records
            </h1>
            <p>Review current plans and expiry dates within your assigned scope.</p>
          </div>
          <div className="page-note">
            <Icon name="pin" small />
            {pageNote(session)}
          </div>
        </header>
        <Table label="Membership records" columns={MEMBERS_COLUMNS} rows={[]} />
        <Empty title="No membership records">Membership records will appear here when they are available.</Empty>
        <div className="actions">
          <Button variant="secondary">View record</Button>
        </div>
      </section>
    );
  }

  return (
    <section className="view" aria-labelledby="view-title">
      <header className="page-head">
        <div>
          <div className="eyebrow">{surface.eyebrow}</div>
          <h1 id="view-title" tabIndex="-1">
            {item.label}
          </h1>
          <p>No records are available for this view.</p>
        </div>
        <div className="page-note">
          <Icon name="pin" small />
          {pageNote(session)}
        </div>
      </header>
      <Empty
        title={`${item.label} not released yet`}
        action={
          item.key === "schedule" ? (
            <Button variant="primary" icon="calendar" onClick={() => onOpenDialog("publish-class")}>
              Publish class
            </Button>
          ) : null
        }
      >
        Records will appear here when they are available.
      </Empty>
    </section>
  );
}

export default function AppShell() {
  const [health, setHealth] = useState("checking");
  const [session, setSession] = useState(null);
  const [serviceError, setServiceError] = useState("");
  const [activeKey, setActiveKey] = useState("");
  const [theme, setTheme] = useState("light");
  const [dialogKey, setDialogKey] = useState("");
  const [committedActions, setCommittedActions] = useState(0);

  const surface = useMemo(() => surfaceForSession(session), [session]);
  const navItems = useMemo(() => {
    if (!surface) {
      return [];
    }
    return surface.items.filter((item) => capabilityAllowed(session, item));
  }, [session, surface]);

  const activeItem = navItems.find((item) => item.key === activeKey) ?? navItems[0] ?? null;

  useEffect(() => {
    document.documentElement.style.colorScheme = theme;
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  useEffect(() => {
    let active = true;

    Promise.allSettled([getHealth(), getSession()])
      .then(([healthResult, sessionResult]) => {
        if (!active) {
          return;
        }

        if (healthResult.status === "fulfilled") {
          setHealth(healthResult.value?.status ?? "ok");
        } else {
          setHealth("unavailable");
        }

        if (sessionResult.status === "fulfilled") {
          setSession(sessionResult.value);
          setServiceError("");
        } else {
          setSession({ authenticated: false, roles: [], scope: { branches: [], allBranches: false } });
          setServiceError(sessionResult.reason?.message || "Session service unavailable.");
        }
      })
      .catch(() => {
        if (active) {
          setHealth("unavailable");
          setSession({ authenticated: false, roles: [], scope: { branches: [], allBranches: false } });
          setServiceError("Service unavailable.");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const params = new globalThis.URLSearchParams(globalThis.location.search);
    const invitationId = params.get("invitationId") ?? params.get("invitation");
    const token = params.get("token");

    if (!invitationId || !token) {
      return;
    }

    acceptInvitation(invitationId, token)
      .then(() => {
        globalThis.history.replaceState({}, "", globalThis.location.pathname);
      })
      .catch((error) => {
        setServiceError(error.message || "Account activation failed.");
      });
  }, []);

  useEffect(() => {
    if (!activeKey && navItems[0]) {
      setActiveKey(navItems[0].key);
    }
    if (activeKey && navItems.length > 0 && !navItems.some((item) => item.key === activeKey)) {
      setActiveKey(navItems[0].key);
    }
  }, [activeKey, navItems]);

  const dialog = dialogKey ? DIALOG_CONTENT[dialogKey] : null;

  return (
    <>
      <a className="skip btn btn-secondary" href="#main">
        Skip to content
      </a>
      <header className="header">
        <div className="top wrap">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true">
              <Icon name="check" />
            </span>
            <div>
              <div className="brand-name">Gym Management Platform</div>
              <div className="brand-sub">{surface?.title ?? "Session required"}</div>
            </div>
          </div>
          <div className="top-tools">
            <Tag tone={health === "unavailable" ? "error" : "success"} icon={health === "unavailable" ? undefined : "check"}>
              {health === "checking" ? "Checking service" : `Service ${health}`}
            </Tag>
            <Button
              variant="ghost"
              icon="sun"
              onClick={() => setTheme((value) => (value === "light" ? "dark" : "light"))}
              aria-label="Toggle theme"
            />
            <span className="small muted">{session?.identity?.displayName ?? "Account"}</span>
          </div>
        </div>
        <div className="nav-shell">
          <nav className="nav wrap" aria-label="Primary navigation">
            {navItems.map((item) => (
              <button
                type="button"
                key={item.key}
                aria-current={activeItem?.key === item.key ? "page" : undefined}
                onClick={() => setActiveKey(item.key)}
              >
                <Icon name={item.icon} small />
                {item.label}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main className="wrap" id="main">
        <div className="stack">
          {serviceError ? <ErrorMessage>{serviceError}</ErrorMessage> : null}
          {!surface || !activeItem ? (
            <Empty title="No released capabilities">
              Your account session has not returned a released member, front-desk, trainer, or management capability.
            </Empty>
          ) : (
            <ShellView item={activeItem} surface={surface} session={session} onOpenDialog={setDialogKey} />
          )}
          {committedActions > 0 ? <Notice tone="success">Action committed.</Notice> : null}
        </div>
      </main>
      {dialog ? (
        <Dialog
          title={dialog.title}
          open={Boolean(dialog)}
          primaryLabel={dialog.primary}
          onDismiss={() => setDialogKey("")}
          onPrimary={() => {
            setCommittedActions((value) => value + 1);
            setDialogKey("");
          }}
        >
          <p className="dialog-body">{dialog.body}</p>
          {dialog.fields.map(fieldControl)}
        </Dialog>
      ) : null}
      <footer className="footer">
        <div className="wrap">
          <span>Flow vcheck</span>
          <span>{surface?.title ?? "Installable app shell"}</span>
        </div>
      </footer>
    </>
  );
}
