"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  ReactFlowProvider,
  useEdgesState,
  useNodesState,
  type NodeTypes,
} from "@xyflow/react";
import { Copy } from "lucide-react";

import { Button } from "@/components/ui/button";
import { WorkflowFlowNode } from "@/components/workflow/workflow-flow-node";
import type { Workflow } from "@/lib/workflow/types";
import { workflowToFlow } from "@/lib/workflow/workflow-to-flow";

import "@xyflow/react/dist/style.css";

const nodeTypes: NodeTypes = {
  workflowNode: WorkflowFlowNode,
};

function WorkflowDagPanelInner({ workflow }: { workflow: Workflow | null }) {
  const layout = useMemo(
    () => (workflow ? workflowToFlow(workflow) : { nodes: [], edges: [] }),
    [workflow],
  );
  const [nodes, setNodes, onNodesChange] = useNodesState(layout.nodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(layout.edges);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setNodes(layout.nodes);
    setEdges(layout.edges);
  }, [layout.edges, layout.nodes, setEdges, setNodes]);

  const handleCopyJson = useCallback(async () => {
    if (!workflow) {
      return;
    }

    await navigator.clipboard.writeText(JSON.stringify(workflow, null, 2));
    setCopied(true);
    window.setTimeout(() => setCopied(false), 2000);
  }, [workflow]);

  return (
    <div className="flex h-full min-h-0 flex-col border-l border-border bg-muted/20">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold">Workflow DAG</h2>
          <p className="text-xs text-muted-foreground">
            {workflow?.name ?? "Visual workflow preview"}
          </p>
        </div>
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={!workflow}
          onClick={handleCopyJson}
        >
          <Copy className="size-3.5" />
          {copied ? "Copied" : "Copy JSON"}
        </Button>
      </div>

      <div className="relative min-h-0 flex-1">
        {workflow ? (
          <ReactFlow
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
            minZoom={0.4}
            maxZoom={1.5}
            proOptions={{ hideAttribution: true }}
          >
            <Background gap={16} size={1} />
            <Controls showInteractive={false} />
            <MiniMap pannable zoomable />
          </ReactFlow>
        ) : (
          <div className="flex h-full items-center justify-center px-6 text-center">
            <p className="text-sm text-muted-foreground">
              Your workflow will appear here
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export function WorkflowDagPanel({ workflow }: { workflow: Workflow | null }) {
  return (
    <ReactFlowProvider>
      <WorkflowDagPanelInner workflow={workflow} />
    </ReactFlowProvider>
  );
}
