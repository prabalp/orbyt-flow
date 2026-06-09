import { createUIMessageStream, createUIMessageStreamResponse } from "ai";

const MOCK_WORKFLOW = {
  workflow_id: "mock-workflow-001",
  name: "Hello World Workflow",
  version: 1,
  trigger: { type: "manual" },
  nodes: [
    {
      id: "fetch_data",
      type: "http_request",
      config: {
        method: "GET",
        url: "https://api.example.com/data",
      },
    },
    {
      id: "summarize",
      type: "llm_call",
      config: {
        model: "gemini-flash",
      },
    },
  ],
  connections: [{ from: "fetch_data", to: "summarize" }],
};

export async function POST(req: Request) {
  const body = await req.json().catch(() => ({}));
  const chatId = typeof body.chatId === "string" ? body.chatId : undefined;

  const stream = createUIMessageStream({
    execute: async ({ writer }) => {
      const introTextId = "intro-text";
      const workflowTextId = "workflow-text";
      const intro = "I am building your workflow...";
      const workflowBlock = `\n\n\`\`\`json\n${JSON.stringify(
        {
          type: "workflow_update",
          workflow: {
            ...MOCK_WORKFLOW,
            workflow_id: chatId ?? MOCK_WORKFLOW.workflow_id,
          },
        },
        null,
        2,
      )}\n\`\`\``;

      writer.write({ type: "start" });
      writer.write({ type: "start-step" });

      writer.write({ type: "text-start", id: introTextId });

      for (const word of intro.split(" ")) {
        writer.write({
          type: "text-delta",
          id: introTextId,
          delta: `${word} `,
        });
        await new Promise((resolve) => setTimeout(resolve, 120));
      }

      writer.write({ type: "text-end", id: introTextId });

      writer.write({ type: "text-start", id: workflowTextId });
      writer.write({
        type: "text-delta",
        id: workflowTextId,
        delta: workflowBlock,
      });
      writer.write({ type: "text-end", id: workflowTextId });

      writer.write({ type: "finish-step" });
      writer.write({ type: "finish", finishReason: "stop" });
    },
  });

  return createUIMessageStreamResponse({ stream });
}
