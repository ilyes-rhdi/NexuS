import Link from "next/link";

type StatePanelProps = {
  eyebrow?: string;
  title: string;
  description: string;
  tone?: "default" | "error" | "success";
  actionLabel?: string;
  actionHref?: string;
  action?: React.ReactNode;
  compact?: boolean;
};

export function StatePanel({
  eyebrow,
  title,
  description,
  tone = "default",
  actionLabel,
  actionHref,
  action,
  compact = false,
}: StatePanelProps) {
  return (
    <div
      className={`state-panel state-panel--${tone}${compact ? " state-panel--compact" : ""}`}
    >
      {eyebrow ? <p className="eyebrow">{eyebrow}</p> : null}
      <h3>{title}</h3>
      <p>{description}</p>
      {action ? <div className="state-panel__action">{action}</div> : null}
      {!action && actionLabel && actionHref ? (
        <div className="state-panel__action">
          <Link className="button button--secondary" href={actionHref}>
            {actionLabel}
          </Link>
        </div>
      ) : null}
    </div>
  );
}
