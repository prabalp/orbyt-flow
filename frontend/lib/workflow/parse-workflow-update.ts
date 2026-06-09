import type { Workflow, WorkflowUpdate } from "@/lib/workflow/types";

function tryParseWorkflowUpdate(value: unknown): WorkflowUpdate | null {
  if (
    typeof value === "object" &&
    value !== null &&
    "type" in value &&
    value.type === "workflow_update" &&
    "workflow" in value &&
    typeof value.workflow === "object" &&
    value.workflow !== null
  ) {
    return value as WorkflowUpdate;
  }

  return null;
}

function extractJsonCandidates(text: string): string[] {
  const candidates: string[] = [];

  for (const match of text.matchAll(/```json\s*([\s\S]*?)\s*```/g)) {
    if (match[1]) {
      candidates.push(match[1].trim());
    }
  }

  const inlineMatch = text.match(
    /\{[\s\S]*"type"\s*:\s*"workflow_update"[\s\S]*\}/,
  );
  if (inlineMatch?.[0]) {
    candidates.push(inlineMatch[0]);
  }

  return candidates;
}

export function parseWorkflowUpdateFromText(
  text: string,
): WorkflowUpdate | null {
  for (const candidate of extractJsonCandidates(text)) {
    try {
      const parsed = tryParseWorkflowUpdate(JSON.parse(candidate));
      if (parsed) {
        return parsed;
      }
    } catch {
      continue;
    }
  }

  return null;
}

export function stripWorkflowJsonBlocks(text: string): string {
  return text
    .replace(/```json\s*[\s\S]*?\s*```/g, "")
    .replace(/\{[\s\S]*"type"\s*:\s*"workflow_update"[\s\S]*\}/g, "")
    .trim();
}

export function extractLatestWorkflow(
  messageTexts: string[],
): Workflow | null {
  let latest: Workflow | null = null;

  for (const text of messageTexts) {
    const update = parseWorkflowUpdateFromText(text);
    if (update) {
      latest = update.workflow;
    }
  }

  return latest;
}
