"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useChat } from "@ai-sdk/react";
import { DefaultChatTransport } from "ai";
import { Send } from "lucide-react";

import { ThinkingIndicator } from "@/components/chat/thinking-indicator";
import { WorkflowDagPanel } from "@/components/workflow/workflow-dag-panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { getApiUrl } from "@/lib/api-url";
import { cn } from "@/lib/utils";
import {
  extractLatestWorkflow,
  stripWorkflowJsonBlocks,
} from "@/lib/workflow/parse-workflow-update";

function getMessageText(parts: Array<{ type: string; text?: string }>): string {
  return parts
    .filter((part) => part.type === "text" && typeof part.text === "string")
    .map((part) => part.text)
    .join("");
}

export function ChatView({ chatId }: { chatId: string }) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const transport = useMemo(
    () =>
      new DefaultChatTransport({
        api: getApiUrl("/api/chat"),
        body: { chatId },
      }),
    [chatId],
  );

  const { messages, sendMessage, status } = useChat({
    id: chatId,
    transport,
  });

  const assistantTexts = useMemo(
    () =>
      messages
        .filter((message) => message.role === "assistant")
        .map((message) => getMessageText(message.parts)),
    [messages],
  );

  const workflow = useMemo(
    () => extractLatestWorkflow(assistantTexts),
    [assistantTexts],
  );

  const isProcessing = status === "submitted" || status === "streaming";

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, status]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmed = input.trim();
    if (!trimmed || isProcessing) {
      return;
    }

    setInput("");
    await sendMessage({ text: trimmed });
  }

  return (
    <div className="flex h-full min-h-0">
      <section className="flex min-w-0 flex-[3] flex-col border-r border-border">
        <header className="border-b border-border px-4 py-3">
          <p className="text-xs uppercase tracking-wide text-muted-foreground">
            Chat
          </p>
          <h1 className="text-lg font-semibold tracking-tight">
            {workflow?.name ?? "New conversation"}
          </h1>
        </header>

        <div className="min-h-0 flex-1 overflow-y-auto">
          <div className="space-y-4 px-4 py-4">
            {messages.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                Describe the workflow you want to build.
              </p>
            ) : null}

            {messages.map((message) => {
              const text = getMessageText(message.parts);
              const displayText =
                message.role === "assistant"
                  ? stripWorkflowJsonBlocks(text)
                  : text;

              if (!displayText) {
                return null;
              }

              return (
                <div
                  key={message.id}
                  className={cn(
                    "max-w-[85%] rounded-xl px-3 py-2 text-sm leading-relaxed",
                    message.role === "user"
                      ? "ml-auto bg-primary text-primary-foreground"
                      : "bg-muted text-foreground",
                  )}
                >
                  {displayText}
                </div>
              );
            })}

            {isProcessing ? <ThinkingIndicator /> : null}
            <div ref={bottomRef} />
          </div>
        </div>

        <form
          onSubmit={handleSubmit}
          className="flex items-center gap-2 border-t border-border px-4 py-3"
        >
          <Input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Describe your workflow..."
            disabled={isProcessing}
            autoComplete="off"
          />
          <Button type="submit" disabled={isProcessing || !input.trim()}>
            <Send className="size-4" />
            Send
          </Button>
        </form>
      </section>

      <section className="min-w-0 flex-[2]">
        <WorkflowDagPanel workflow={workflow} />
      </section>
    </div>
  );
}
