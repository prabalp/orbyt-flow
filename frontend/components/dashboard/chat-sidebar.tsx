"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Plus } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { getApiUrl } from "@/lib/api-url";
import type { ChatSummary } from "@/lib/workflow/types";
import { cn } from "@/lib/utils";

export function ChatSidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const [chats, setChats] = useState<ChatSummary[]>([]);

  useEffect(() => {
    let cancelled = false;

    async function loadChats() {
      try {
        const response = await fetch(getApiUrl("/api/chats"));
        if (!response.ok) {
          return;
        }

        const data = (await response.json()) as ChatSummary[];
        if (!cancelled) {
          setChats(Array.isArray(data) ? data : []);
        }
      } catch {
        if (!cancelled) {
          setChats([]);
        }
      }
    }

    void loadChats();

    return () => {
      cancelled = true;
    };
  }, []);

  function handleNewChat() {
    router.push(`/chat/${crypto.randomUUID()}`);
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="p-3">
        <Button className="w-full justify-start gap-2" onClick={handleNewChat}>
          <Plus className="size-4" />
          New Chat
        </Button>
      </div>

      <Separator />

      <ScrollArea className="min-h-0 flex-1">
        <div className="space-y-1 p-3">
          {chats.length === 0 ? (
            <p className="px-2 py-1 text-xs text-muted-foreground">
              No past chats yet
            </p>
          ) : (
            chats.map((chat) => {
              const href = `/chat/${chat.id}`;
              const isActive = pathname === href;

              return (
                <Link
                  key={chat.id}
                  href={href}
                  className={cn(
                    "block rounded-md px-3 py-2 text-sm transition-colors",
                    isActive
                      ? "bg-sidebar-accent text-sidebar-accent-foreground"
                      : "text-sidebar-foreground hover:bg-sidebar-accent/60 hover:text-sidebar-accent-foreground",
                  )}
                >
                  <p className="truncate font-medium">{chat.title}</p>
                </Link>
              );
            })
          )}
        </div>
      </ScrollArea>
    </div>
  );
}
