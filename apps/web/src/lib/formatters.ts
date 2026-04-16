const relativeFormatter = new Intl.RelativeTimeFormat("en", {
  numeric: "auto",
});
const agentLabels: Record<string, string> = {
  orchestrator: "General reasoning guide",
  librarian: "Study resource assistant",
  notes: "Notes assistant",
  "patient-simulator": "Patient simulator",
  "clinical-coach": "Clinical coach",
};

export function formatRelativeTime(value: string) {
  const date = new Date(value);
  const difference = date.getTime() - Date.now();
  const minutes = Math.round(difference / (1000 * 60));
  const hours = Math.round(minutes / 60);
  const days = Math.round(hours / 24);

  if (Math.abs(minutes) < 60) {
    return relativeFormatter.format(minutes, "minute");
  }
  if (Math.abs(hours) < 24) {
    return relativeFormatter.format(hours, "hour");
  }

  return relativeFormatter.format(days, "day");
}

export function formatTimestamp(value: string) {
  return new Intl.DateTimeFormat("en", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function formatDifficulty(value: string) {
  if (!value) {
    return "General";
  }
  return value.charAt(0).toUpperCase() + value.slice(1);
}

export function summarizeText(value: string, limit = 140) {
  if (!value) {
    return "";
  }
  if (value.length <= limit) {
    return value;
  }
  return `${value.slice(0, limit - 3).trimEnd()}...`;
}

export function getInitials(name: string) {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? "")
    .join("");
}

export function normalizeWhitespace(value: string) {
  return value.replace(/\s+/g, " ").trim();
}

export function formatAgentId(value: string) {
  return agentLabels[value] ?? value;
}
