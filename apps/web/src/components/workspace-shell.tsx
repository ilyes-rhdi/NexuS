"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { Icon } from "@/components/icons";
import { useAuth } from "@/lib/auth-context";
import { getInitials } from "@/lib/formatters";

const navigation = [
  { href: "/dashboard", label: "Dashboard", icon: "dashboard" as const },
  { href: "/chat", label: "Chat", icon: "chat" as const },
  { href: "/library", label: "Library", icon: "library" as const },
  { href: "/notes", label: "Notes", icon: "notes" as const },
  { href: "/simulation", label: "Simulation", icon: "simulation" as const },
];

export function WorkspaceShell({
  title,
  description,
  children,
  topBar,
  hideHeader = false,
  headerActions,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
  topBar?: React.ReactNode;
  hideHeader?: boolean;
  headerActions?: React.ReactNode;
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
          <p className="eyebrow">The Clinical Atelier</p>
          <h1>Preparing your learning workspace</h1>
          <p>
            We are loading your dashboard, saved notes, and active study tools
            for this educational session.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="atelier-shell">
      <aside className="atelier-sidebar">
        <div className="atelier-sidebar__section">
          <Link className="atelier-brand" href="/dashboard">
            <div className="atelier-brand__mark">A</div>
            <div className="atelier-brand__copy">
              <p className="eyebrow">Educational platform</p>
              <h1>The Clinical Atelier</h1>
              <p>Clinical reasoning practice for serious medical learning.</p>
            </div>
          </Link>
        </div>

        <nav className="atelier-nav">
          {navigation.map((item) => {
            const isActive =
              item.href === "/simulation"
                ? pathname.startsWith("/simulation")
                : pathname === item.href;

            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={isActive ? "page" : undefined}
                className={
                  isActive
                    ? "atelier-nav__link atelier-nav__link--active"
                    : "atelier-nav__link"
                }
              >
                <Icon className="atelier-nav__icon" name={item.icon} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="atelier-sidebar__section atelier-sidebar__section--fill">
          <div className="atelier-sidebar__card">
            <p className="eyebrow">Safety boundary</p>
            <h3>Educational mode only</h3>
            <p>
              This workspace supports clinical reasoning training. It does not
              diagnose, triage, or manage real patients.
            </p>
          </div>
        </div>

        <div className="atelier-sidebar__footer">
          <div className="atelier-user-card">
            <div className="atelier-user-card__avatar">
              {getInitials(user.fullName)}
            </div>
            <div>
              <strong>{user.fullName}</strong>
              <span>{user.email}</span>
            </div>
          </div>
          <button
            className="button button--secondary button--full"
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

      <main className="atelier-main">
        <div className="atelier-main__topbar">
          {topBar ?? (
            <div className="atelier-topbar">
              <div className="atelier-topbar__copy">
                <span className="pill">Learning session</span>
                <span className="pill pill--subtle">{user.role}</span>
              </div>
              <div className="atelier-topbar__copy atelier-topbar__copy--right">
                <span className="pill pill--ghost">Educational use only</span>
              </div>
            </div>
          )}
        </div>

        <div className="atelier-main__body">
          {!hideHeader ? (
            <header className="page-header">
              <div className="page-header__copy">
                <p className="eyebrow">{user.role}</p>
                <h2>{title}</h2>
                <p>{description}</p>
              </div>
              {headerActions ? (
                <div className="page-header__actions">{headerActions}</div>
              ) : null}
            </header>
          ) : null}
          <section>{children}</section>
        </div>
      </main>
    </div>
  );
}
