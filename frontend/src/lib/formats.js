const DATE_ZONE = "UTC";
const DATE_TIME_ZONE = "America/New_York";

const dateFormatter = new Intl.DateTimeFormat("en-US", {
  month: "short",
  day: "numeric",
  year: "numeric",
  timeZone: DATE_ZONE
});

const dateTimeFormatter = new Intl.DateTimeFormat("en-US", {
  month: "short",
  day: "numeric",
  hour: "numeric",
  minute: "2-digit",
  timeZone: DATE_TIME_ZONE,
  timeZoneName: "short"
});

const quarterFormatter = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 0
});

export function formatDate(value) {
  if (typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return dateFormatter.format(new Date(`${value}T00:00:00Z`));
  }

  return dateFormatter.format(new Date(value));
}

export function formatDateTime(value) {
  return dateTimeFormatter.format(value);
}

export function formatPeriod(value) {
  const [year, quarter] = value;
  return `Q${quarterFormatter.format(quarter)} ${String(year)}`;
}

export const formats = {
  date: formatDate,
  dateTime: formatDateTime,
  period: formatPeriod
};
