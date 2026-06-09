"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Calendar,
  KeyRound,
  MessageSquare,
  Settings,
  type LucideIcon,
} from "lucide-react";

import { ChatSidebar } from "@/components/dashboard/chat-sidebar";
import { cn } from "@/lib/utils";

const navItems: {
  label: string;
  href: string;
  icon: LucideIcon;
  isActive: (pathname: string) => boolean;
}[] = [
  {
    label: "Chats",
    href: "/chat/new",
    icon: MessageSquare,
    isActive: (pathname) => pathname.startsWith("/chat"),
  },
  {
    label: "Secrets",
    href: "/secrets",
    icon: KeyRound,
    isActive: (pathname) => pathname.startsWith("/secrets"),
  },
  {
    label: "Schedules",
    href: "/schedules",
    icon: Calendar,
    isActive: (pathname) => pathname.startsWith("/schedules"),
  },
  {
    label: "Settings",
    href: "/settings",
    icon: Settings,
    isActive: (pathname) => pathname.startsWith("/settings"),
  },
];

export function DashboardShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isChatRoute = pathname.startsWith("/chat");

  return (
    <div className="flex h-screen">
      <aside className="flex w-[240px] shrink-0 flex-col border-r border-border bg-sidebar">
        <div className="border-b border-sidebar-border px-4 py-5">
          <span className="text-sm font-semibold text-sidebar-foreground">
            Orbyt Flow
          </span>
        </div>

        {isChatRoute ? (
          <ChatSidebar />
        ) : (
          <nav className="flex flex-1 flex-col gap-1 p-3">
            {navItems.map(({ label, href, icon: Icon, isActive }) => {
              const active = isActive(pathname);

              return (
                <Link
                  key={href}
                  href={href}
                  className={cn(
                    "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                    active
                      ? "bg-sidebar-accent text-sidebar-accent-foreground"
                      : "text-sidebar-foreground hover:bg-sidebar-accent/60 hover:text-sidebar-accent-foreground",
                  )}
                >
                  <Icon className="size-4 shrink-0" />
                  {label}
                </Link>
              );
            })}
          </nav>
        )}

        {isChatRoute ? (
          <nav className="border-t border-sidebar-border p-3">
            {navItems.map(({ label, href, icon: Icon, isActive }) => {
              const active = isActive(pathname);

              return (
                <Link
                  key={href}
                  href={href}
                  className={cn(
                    "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                    active
                      ? "bg-sidebar-accent text-sidebar-accent-foreground"
                      : "text-sidebar-foreground hover:bg-sidebar-accent/60 hover:text-sidebar-accent-foreground",
                  )}
                >
                  <Icon className="size-4 shrink-0" />
                  {label}
                </Link>
              );
            })}
          </nav>
        ) : null}
      </aside>

      <main
        className={cn(
          "min-w-0 flex-1",
          isChatRoute ? "overflow-hidden" : "overflow-auto",
        )}
      >
        {children}
      </main>
    </div>
  );
}
