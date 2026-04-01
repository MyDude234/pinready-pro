"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/niche", label: "Niche settings" },
  { href: "/products", label: "Products" },
  { href: "/generate", label: "Generate pin" },
  { href: "/scheduler", label: "Scheduler" },
  { href: "/pinterest-accounts", label: "Pinterest accounts" },
  { href: "/history", label: "History" },
];

export function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">PinReady Pro</div>
        <nav className="nav">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className={path === l.href ? "active" : ""}
            >
              {l.label}
            </Link>
          ))}
        </nav>
      </aside>
      <main className="main">{children}</main>
    </div>
  );
}
