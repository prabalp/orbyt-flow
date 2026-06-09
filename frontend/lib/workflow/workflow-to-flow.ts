import type { Edge, Node } from "@xyflow/react";

import type { Workflow } from "@/lib/workflow/types";

const NODE_WIDTH = 180;
const NODE_HEIGHT = 72;
const HORIZONTAL_GAP = 80;
const VERTICAL_GAP = 100;

function computeNodeLayers(workflow: Workflow): Map<string, number> {
  const layers = new Map<string, number>();
  const incoming = new Map<string, Set<string>>();

  for (const node of workflow.nodes) {
    incoming.set(node.id, new Set());
  }

  for (const connection of workflow.connections) {
    incoming.get(connection.to)?.add(connection.from);
  }

  const roots = workflow.nodes
    .map((node) => node.id)
    .filter((id) => (incoming.get(id)?.size ?? 0) === 0);

  const queue = [...roots.map((id) => ({ id, layer: 0 }))];
  const visited = new Set<string>();

  while (queue.length > 0) {
    const current = queue.shift();
    if (!current || visited.has(current.id)) {
      continue;
    }

    visited.add(current.id);
    layers.set(current.id, current.layer);

    for (const connection of workflow.connections) {
      if (connection.from !== current.id) {
        continue;
      }

      queue.push({
        id: connection.to,
        layer: current.layer + 1,
      });
    }
  }

  for (const node of workflow.nodes) {
    if (!layers.has(node.id)) {
      layers.set(node.id, 0);
    }
  }

  return layers;
}

export function workflowToFlow(workflow: Workflow): {
  nodes: Node[];
  edges: Edge[];
} {
  const layers = computeNodeLayers(workflow);
  const layerCounts = new Map<number, number>();

  const nodes: Node[] = workflow.nodes.map((node) => {
    const layer = layers.get(node.id) ?? 0;
    const indexInLayer = layerCounts.get(layer) ?? 0;
    layerCounts.set(layer, indexInLayer + 1);

    return {
      id: node.id,
      type: "workflowNode",
      position: {
        x: layer * (NODE_WIDTH + HORIZONTAL_GAP),
        y: indexInLayer * (NODE_HEIGHT + VERTICAL_GAP),
      },
      data: {
        label: node.id,
        nodeType: node.type,
      },
    };
  });

  const edges: Edge[] = workflow.connections.map((connection) => ({
    id: `${connection.from}-${connection.to}`,
    source: connection.from,
    target: connection.to,
    animated: true,
  }));

  return { nodes, edges };
}
