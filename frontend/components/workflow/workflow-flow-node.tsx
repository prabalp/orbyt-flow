"use client";

import { Handle, Position, type NodeProps } from "@xyflow/react";

import { cn } from "@/lib/utils";
import { getNodeColorClass } from "@/lib/workflow/node-colors";

export type WorkflowNodeData = {
  label: string;
  nodeType: string;
};

export function WorkflowFlowNode({ data }: NodeProps) {
  const nodeData = data as WorkflowNodeData;

  return (
    <div
      className={cn(
        "min-w-[160px] rounded-lg border-2 px-3 py-2 shadow-sm",
        getNodeColorClass(nodeData.nodeType),
      )}
    >
      <Handle type="target" position={Position.Left} className="!bg-foreground" />
      <p className="truncate text-xs font-medium">{nodeData.label}</p>
      <p className="mt-1 text-[11px] uppercase tracking-wide opacity-80">
        {nodeData.nodeType}
      </p>
      <Handle type="source" position={Position.Right} className="!bg-foreground" />
    </div>
  );
}
