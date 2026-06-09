export interface WorkflowNode {
  id: string;
  type: string;
  config?: Record<string, unknown>;
}

export interface WorkflowConnection {
  from: string;
  to: string;
}

export interface Workflow {
  workflow_id?: string;
  user_id?: string;
  name?: string;
  version?: number;
  trigger?: { type: string };
  nodes: WorkflowNode[];
  connections: WorkflowConnection[];
  error_handler?: Record<string, unknown>;
  created_at?: string;
  updated_at?: string;
}

export interface WorkflowUpdate {
  type: "workflow_update";
  workflow: Workflow;
}

export interface ChatSummary {
  id: string;
  title: string;
  updatedAt: string;
}
