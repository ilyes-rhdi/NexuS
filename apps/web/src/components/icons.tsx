type IconName =
  | "dashboard"
  | "chat"
  | "library"
  | "notes"
  | "simulation"
  | "settings"
  | "support"
  | "search"
  | "history"
  | "bell"
  | "folder"
  | "research"
  | "anatomy"
  | "plus"
  | "spark"
  | "bolt"
  | "link"
  | "image"
  | "bold"
  | "italic"
  | "list";

type IconProps = {
  name: IconName;
  className?: string;
};

export function Icon({ name, className }: IconProps) {
  return (
    <svg
      aria-hidden="true"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth="1.85"
      viewBox="0 0 24 24"
    >
      {iconPaths[name]}
    </svg>
  );
}

const iconPaths: Record<IconName, ReactNode> = {
  dashboard: (
    <>
      <rect height="7" rx="1.5" width="7" x="3" y="3" />
      <rect height="7" rx="1.5" width="7" x="14" y="3" />
      <rect height="7" rx="1.5" width="7" x="3" y="14" />
      <rect height="7" rx="1.5" width="7" x="14" y="14" />
    </>
  ),
  chat: (
    <>
      <path d="M5 6.5A2.5 2.5 0 0 1 7.5 4h9A2.5 2.5 0 0 1 19 6.5v6A2.5 2.5 0 0 1 16.5 15H11l-4.5 4v-4H7.5A2.5 2.5 0 0 1 5 12.5z" />
    </>
  ),
  library: (
    <>
      <path d="M5 4.5A2.5 2.5 0 0 1 7.5 2h9A2.5 2.5 0 0 1 19 4.5V19a2 2 0 0 0-2-2H7.5A2.5 2.5 0 0 0 5 19z" />
      <path d="M7 6h8" />
      <path d="M7 10h8" />
    </>
  ),
  notes: (
    <>
      <path d="M8 4h8l3 3v11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z" />
      <path d="M14 4v4h4" />
      <path d="M9 13h6" />
      <path d="M9 16h4" />
    </>
  ),
  simulation: (
    <>
      <path d="M12 3v6" />
      <path d="m9 6 3-3 3 3" />
      <path d="M7 10a5 5 0 1 0 10 0" />
      <path d="M12 15v6" />
      <path d="m9 18 3 3 3-3" />
    </>
  ),
  settings: (
    <>
      <circle cx="12" cy="12" r="3.2" />
      <path d="M19.4 15a1 1 0 0 0 .2 1.1l.1.1a1 1 0 0 1 0 1.4l-1 1a1 1 0 0 1-1.4 0l-.1-.1a1 1 0 0 0-1.1-.2 1 1 0 0 0-.6.9V20a1 1 0 0 1-1 1h-1.4a1 1 0 0 1-1-1v-.2a1 1 0 0 0-.6-.9 1 1 0 0 0-1.1.2l-.1.1a1 1 0 0 1-1.4 0l-1-1a1 1 0 0 1 0-1.4l.1-.1a1 1 0 0 0 .2-1.1 1 1 0 0 0-.9-.6H4a1 1 0 0 1-1-1v-1.4a1 1 0 0 1 1-1h.2a1 1 0 0 0 .9-.6 1 1 0 0 0-.2-1.1L4.8 8.7a1 1 0 0 1 0-1.4l1-1a1 1 0 0 1 1.4 0l.1.1a1 1 0 0 0 1.1.2 1 1 0 0 0 .6-.9V4a1 1 0 0 1 1-1h1.4a1 1 0 0 1 1 1v.2a1 1 0 0 0 .6.9 1 1 0 0 0 1.1-.2l.1-.1a1 1 0 0 1 1.4 0l1 1a1 1 0 0 1 0 1.4l-.1.1a1 1 0 0 0-.2 1.1 1 1 0 0 0 .9.6H20a1 1 0 0 1 1 1v1.4a1 1 0 0 1-1 1h-.2a1 1 0 0 0-.9.6z" />
    </>
  ),
  support: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M9.3 9.2A2.8 2.8 0 0 1 12 7.8c1.6 0 2.8 1 2.8 2.4 0 1.7-1.8 2.2-2.6 3.2-.2.2-.2.4-.2.7" />
      <circle cx="12" cy="16.8" r=".8" fill="currentColor" stroke="none" />
    </>
  ),
  search: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="m16 16 4.5 4.5" />
    </>
  ),
  history: (
    <>
      <path d="M4 12a8 8 0 1 0 2.3-5.7" />
      <path d="M4 4v4h4" />
      <path d="M12 8v4l2.5 1.5" />
    </>
  ),
  bell: (
    <>
      <path d="M8 18h8" />
      <path d="M10.3 20a2 2 0 0 0 3.4 0" />
      <path d="M18 15V11a6 6 0 1 0-12 0v4l-2 2h16z" />
    </>
  ),
  folder: (
    <>
      <path d="M3 7.5A2.5 2.5 0 0 1 5.5 5H10l2 2h6.5A2.5 2.5 0 0 1 21 9.5v7A2.5 2.5 0 0 1 18.5 19h-13A2.5 2.5 0 0 1 3 16.5z" />
    </>
  ),
  research: (
    <>
      <path d="M9 3h6" />
      <path d="M10 3v4l-4.2 7.5A3 3 0 0 0 8.4 19h7.2a3 3 0 0 0 2.6-4.5L14 7V3" />
    </>
  ),
  anatomy: (
    <>
      <circle cx="12" cy="7" r="2.2" />
      <path d="M12 9.2V21" />
      <path d="M8.2 13.2 12 11l3.8 2.2" />
      <path d="M9 21c0-2 1.2-4 3-4s3 2 3 4" />
    </>
  ),
  plus: (
    <>
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </>
  ),
  spark: (
    <>
      <path d="m12 2 1.6 4.8L18 8.4l-4.4 1.6L12 14.8l-1.6-4.8L6 8.4l4.4-1.6z" />
    </>
  ),
  bolt: (
    <>
      <path d="M13 2 5 13h5l-1 9 8-11h-5z" />
    </>
  ),
  link: (
    <>
      <path d="M10.2 13.8 8 16a3 3 0 1 1-4.2-4.2L6 9.6" />
      <path d="m13.8 10.2 2.2-2.2a3 3 0 1 1 4.2 4.2L18 14.4" />
      <path d="M8.5 15.5 15.5 8.5" />
    </>
  ),
  image: (
    <>
      <rect height="14" rx="2.5" width="18" x="3" y="5" />
      <circle cx="9" cy="10" r="1.3" />
      <path d="m21 16-4.4-4.4a1.5 1.5 0 0 0-2.1 0L7 19" />
    </>
  ),
  bold: (
    <>
      <path d="M8 5h5a3 3 0 1 1 0 6H8z" />
      <path d="M8 11h5.5a3.5 3.5 0 1 1 0 7H8z" />
    </>
  ),
  italic: (
    <>
      <path d="M14 5h6" />
      <path d="M4 19h6" />
      <path d="M14 5 10 19" />
    </>
  ),
  list: (
    <>
      <path d="M9 7h11" />
      <path d="M9 12h11" />
      <path d="M9 17h11" />
      <circle cx="5" cy="7" fill="currentColor" r="1.1" stroke="none" />
      <circle cx="5" cy="12" fill="currentColor" r="1.1" stroke="none" />
      <circle cx="5" cy="17" fill="currentColor" r="1.1" stroke="none" />
    </>
  ),
};
import type { ReactNode } from "react";
