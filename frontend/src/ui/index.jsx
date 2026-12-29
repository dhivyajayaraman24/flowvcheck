import { useEffect, useRef } from "react";

const ICON_PATHS = {
  alert: <path d="M12 9v4m0 4h.01M10.3 4.1 2.5 18a2 2 0 0 0 1.7 3h15.6a2 2 0 0 0 1.7-3L13.7 4.1a2 2 0 0 0-3.4 0Z" />,
  bell: <path d="M18 8a6 6 0 1 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4" />,
  calendar: <path d="M8 2v4m8-4v4M3 10h18M5 4h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z" />,
  card: <path d="M3 7h18M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Zm2 9h4" />,
  chart: <path d="M4 19V5m0 14h16M8 16v-5m4 5V8m4 8v-3" />,
  check: <path d="m5 12 4 4L19 6" />,
  clock: <path d="M12 6v6l4 2M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z" />,
  close: <path d="m18 6-12 12M6 6l12 12" />,
  info: <path d="M12 16v-4m0-4h.01M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z" />,
  list: <path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01" />,
  pin: <><path d="M20 10c0 5-8 10-8 10S4 15 4 10a8 8 0 1 1 16 0Z" /><circle cx="12" cy="10" r="3" /></>,
  qr: <path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM18 14h2v6h-4v-2h2zM14 18h2v2h-2z" />,
  scan: <path d="M4 7V5a1 1 0 0 1 1-1h2m10 0h2a1 1 0 0 1 1 1v2m0 10v2a1 1 0 0 1-1 1h-2m-10 0H5a1 1 0 0 1-1-1v-2m0-5h16" />,
  sun: <path d="M12 2v2m0 16v2m10-10h-2M4 12H2m17.1-7.1-1.4 1.4M6.3 17.7l-1.4 1.4m14.2 0-1.4-1.4M6.3 6.3 4.9 4.9M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10Z" />,
  users: <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm13 10v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8" />
};

export function Icon({ name, small = false }) {
  return (
    <svg
      className={small ? "icon icon-small" : "icon"}
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {ICON_PATHS[name] ?? ICON_PATHS.info}
    </svg>
  );
}

export function Button({ variant = "secondary", icon, iconOnly = false, children, className = "", ...props }) {
  const classes = ["btn", `btn-${variant}`, iconOnly ? "btn-icon" : "", className].filter(Boolean).join(" ");
  return (
    <button type="button" className={classes} {...props}>
      {icon ? <Icon name={icon} /> : null}
      {children}
    </button>
  );
}

export function Tag({ tone = "neutral", icon, children }) {
  return (
    <span className={`tag tag-${tone}`}>
      {icon ? <Icon name={icon} small /> : null}
      {children}
    </span>
  );
}

export function Panel({ children, className = "", as: Component = "section", ...props }) {
  return (
    <Component className={["surface", className].filter(Boolean).join(" ")} {...props}>
      {children}
    </Component>
  );
}

export function FiltersBar({ children, ...props }) {
  return (
    <form className="form-row" {...props}>
      {children}
    </form>
  );
}

export function Tabs({ label, items, activeKey, onSelect }) {
  return (
    <div className="tabs" role="tablist" aria-label={label}>
      {items.map((item) => (
        <Button
          key={item.key}
          role="tab"
          aria-selected={item.key === activeKey}
          aria-controls={`${item.key}-panel`}
          tabIndex={item.key === activeKey ? 0 : -1}
          onClick={() => onSelect(item.key)}
        >
          {item.name}
        </Button>
      ))}
    </div>
  );
}

export function MetricCard({ title, value, body }) {
  return (
    <article className="card">
      <h2 className="card-title">{title}</h2>
      <div className="metric">{value}</div>
      {body ? <p className="card-body">{body}</p> : null}
    </article>
  );
}

export function Notice({ tone = "info", children }) {
  return (
    <div className={`notice notice-${tone}`} role={tone === "error" ? "alert" : undefined}>
      <Icon name={tone === "success" ? "check" : tone === "info" ? "info" : "alert"} />
      <span>{children}</span>
    </div>
  );
}

export function ErrorMessage({ children }) {
  return <Notice tone="error">{children}</Notice>;
}

export function Empty({ title, children, action }) {
  return (
    <article className="card">
      <span className="glyph">
        <Icon name="info" />
      </span>
      <h3 className="card-title">{title}</h3>
      <p className="card-body">{children}</p>
      {action ? <div className="actions">{action}</div> : null}
    </article>
  );
}

export function Table({ label, columns, rows }) {
  return (
    <div className="table-wrap" tabIndex="0" role="region" aria-label={label}>
      <table className="table" aria-label={label}>
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column} scope="col">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              {row.cells.map((cell, index) => (
                <td key={`${row.id}-${columns[index]}`}>{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Dialog({ title, open, children, primaryLabel, onPrimary, onDismiss }) {
  const ref = useRef(null);

  useEffect(() => {
    const node = ref.current;
    if (!node) {
      return undefined;
    }

    if (open && !node.open) {
      node.showModal();
    }
    if (!open && node.open) {
      node.close();
    }

    const handleCancel = (event) => {
      event.preventDefault();
      onDismiss();
    };
    node.addEventListener("cancel", handleCancel);
    return () => node.removeEventListener("cancel", handleCancel);
  }, [onDismiss, open]);

  return (
    <dialog className="dialog" ref={ref} aria-labelledby="dialog-title">
      <div className="dialog-top">
        <h2 className="dialog-title" id="dialog-title">
          {title}
        </h2>
        <Button variant="ghost" icon="close" iconOnly aria-label="Close dialog" onClick={onDismiss} />
      </div>
      <form
        className="stack"
        onSubmit={(event) => {
          event.preventDefault();
          onPrimary();
        }}
      >
        {children}
        <div className="dialog-actions">
          <Button variant="secondary" onClick={onDismiss}>
            Cancel
          </Button>
          <Button variant="primary" type="submit">
            {primaryLabel}
          </Button>
        </div>
      </form>
    </dialog>
  );
}
