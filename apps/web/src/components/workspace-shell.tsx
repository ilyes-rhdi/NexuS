"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/lib/auth-context";

const navigation = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/chat", label: "Chat" },
  { href: "/library", label: "Library" },
  { href: "/notes", label: "Notes" },
];

export function WorkspaceShell({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, loading, signOut } = useAuth();

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, router, user]);

  if (loading || !user) {
    return (
      <div className="workspace-loader">
        <div className="workspace-loader__panel">
          <p className="eyebrow">Preparing workspace</p>
          <h1>Loading your study environment</h1>
        </div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand-mark">N</div>
          <div className="sidebar__brand-copy">
            <p className="eyebrow">Clinical reasoning lab</p>
            <h1>NexuS</h1>
          </div>
        </div>
        <nav className="sidebar__nav">
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={pathname === item.href ? "nav-link nav-link--active" : "nav-link"}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="sidebar__footer">
          <p className="eyebrow">Simulation routes</p>
          <Link href="/simulation/demo" className="nav-link">
            Open demo session view
          </Link>
          <button
            className="button button--secondary"
            onClick={async () => {
              await signOut();
              router.push("/login");
            }}
            type="button"
          >
            Sign out
          </button>
        </div>
      </aside>
      <main className="workspace">
        <header className="workspace__header">
          <div>
            <p className="eyebrow">{user.role}</p>
            <h2>{title}</h2>
            <p className="workspace__description">{description}</p>
          </div>
          <div className="workspace__user-card">
            <span>{user.fullName}</span>
            <span>{user.email}</span>
          </div>
        </header>
        <section>{children}</section>
      </main>
    </div>
  );
}

