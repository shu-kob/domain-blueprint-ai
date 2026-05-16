import { useCallback, useEffect, useMemo } from "react";
import ReactFlow, {
  Background,
  Controls,
  Edge,
  MarkerType,
  Node,
  NodeChange,
  NodeDragHandler,
  ReactFlowProvider,
  applyNodeChanges,
} from "reactflow";

import { api } from "../api/client";
import type { Diagram } from "../types";
import { UmlNodeView } from "./UmlNode";

const nodeTypes = { uml: UmlNodeView };

interface Props {
  diagram: Diagram;
  onDiagramUpdate: (d: Diagram) => void;
  nodes: Node[];
  setNodes: (nodes: Node[]) => void;
}

export function Canvas({ diagram, onDiagramUpdate, nodes, setNodes }: Props) {
  const edges: Edge[] = useMemo(
    () =>
      diagram.edges.map((e) => ({
        id: e.edge_id,
        source: e.source_node_id,
        target: e.target_node_id,
        label: e.label ?? undefined,
        type: diagram.diagram_type === "sequence" ? "straight" : "default",
        animated: e.relation_type === "message_async",
        markerEnd: { type: MarkerType.ArrowClosed },
        style:
          e.relation_type === "generalization"
            ? { strokeDasharray: "0", stroke: "#a855f7" }
            : e.relation_type === "dependency"
              ? { strokeDasharray: "4 4", stroke: "#94a3b8" }
              : { stroke: "#cbd5e1" },
        labelStyle: { fill: "#e6e8ee", fontSize: 11 },
        labelBgStyle: { fill: "#161a22" },
      })),
    [diagram],
  );

  useEffect(() => {
    setNodes(
      diagram.nodes.map((n) => ({
        id: n.node_id,
        type: "uml",
        position: { x: n.x, y: n.y },
        data: {
          node_type: n.node_type,
          node_name: n.node_name,
          properties: n.properties,
        },
      })),
    );
  }, [diagram, setNodes]);

  const onNodesChange = useCallback(
    (changes: NodeChange[]) => {
      setNodes(applyNodeChanges(changes, nodes));
    },
    [nodes, setNodes],
  );

  const onNodeDragStop: NodeDragHandler = useCallback(
    async (_evt, node) => {
      const updated = await api.moveNode(
        diagram.diagram_id,
        node.id,
        node.position.x,
        node.position.y,
      );
      onDiagramUpdate(updated);
    },
    [diagram.diagram_id, onDiagramUpdate],
  );

  return (
    <ReactFlowProvider>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodesChange={onNodesChange}
        onNodeDragStop={onNodeDragStop}
        fitView
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={20} color="#1f2937" />
        <Controls showInteractive={false} />
      </ReactFlow>
    </ReactFlowProvider>
  );
}
