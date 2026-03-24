"use client";

import { useCallback, useMemo } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  type Connection,
  type Edge,
  type Node,
  type NodeTypes,
  type OnNodesChange,
  type OnEdgesChange,
  type OnConnect,
  BackgroundVariant,
  Panel,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import { HypothesisNode } from "./nodes/hypothesis-node";
import { CodeGenNode } from "./nodes/code-gen-node";
import { SimulatorNode } from "./nodes/simulator-node";
import { AnalyzerNode } from "./nodes/analyzer-node";
import { PaperWriterNode } from "./nodes/paper-writer-node";
import { useBuilderStore } from "@/stores/builder";
import type { ReactFlowNode, ReactFlowEdge, NodeType } from "@/types/api";

// =============================================================================
// Node type mapping
// =============================================================================

const NODE_COMPONENTS: Record<string, React.ElementType> = {
  hypothesis: HypothesisNode,
  code_gen: CodeGenNode,
  simulator: SimulatorNode,
  analyzer: AnalyzerNode,
  paper_writer: PaperWriterNode,
};

// =============================================================================
// Canvas
// =============================================================================

export function PipelineCanvas() {
  const {
    nodes: storeNodes,
    edges: storeEdges,
    onNodesChange: storeOnNodesChange,
    onEdgesChange: storeOnEdgesChange,
    onConnect: storeOnConnect,
    selectNode,
    selectedNodeId,
  } = useBuilderStore();

  // Convert store nodes to React Flow format
  const rfNodes: Node[] = useMemo(
    () =>
      storeNodes.map((n) => ({
        id: n.id,
        type: n.type || n.data?.nodeType || "default",
        position: n.position,
        data: n.data || {},
        selected: n.id === selectedNodeId,
        className: `agent-node-${n.type || n.data?.nodeType}`,
      })),
    [storeNodes, selectedNodeId],
  );

  // Convert store edges to React Flow format
  const rfEdges: Edge[] = useMemo(
    () =>
      storeEdges.map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        sourceHandle: e.sourceHandle,
        targetHandle: e.targetHandle,
        animated: true,
        style: { stroke: "hsl(var(--primary) / 0.6)", strokeWidth: 2 },
      })),
    [storeEdges],
  );

  const handleNodesChange: OnNodesChange = useCallback(
    (changes) => {
      storeOnNodesChange(changes as never[]);
    },
    [storeOnNodesChange],
  );

  const handleEdgesChange: OnEdgesChange = useCallback(
    (changes) => {
      storeOnEdgesChange(changes as never[]);
    },
    [storeOnEdgesChange],
  );

  const handleConnect: OnConnect = useCallback(
    (connection: Connection) => {
      storeOnConnect(connection as never);
    },
    [storeOnConnect],
  );

  const handleNodeClick = useCallback(
    (_: React.MouseEvent, node: Node) => {
      selectNode(node.id);
    },
    [selectNode],
  );

  const handlePaneClick = useCallback(() => {
    selectNode(null);
  }, [selectNode]);

  return (
    <div className="h-full w-full">
      <ReactFlow
        nodes={rfNodes}
        edges={rfEdges}
        onNodesChange={handleNodesChange}
        onEdgesChange={handleEdgesChange}
        onConnect={handleConnect}
        onNodeClick={handleNodeClick}
        onPaneClick={handlePaneClick}
        nodeTypes={NODE_COMPONENTS as NodeTypes}
        fitView
        snapToGrid
        snapGrid={[16, 16]}
        defaultEdgeOptions={{
          animated: true,
          style: { stroke: "hsl(var(--primary) / 0.6)", strokeWidth: 2 },
        }}
        proOptions={{ hideAttribution: true }}
        className="pipeline-canvas"
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={24}
          size={1}
          color="hsl(var(--border) / 0.4)"
        />
        <Controls className="rounded-lg border border-border bg-card shadow-sm" />
        <MiniMap
          className="rounded-lg border border-border bg-card shadow-sm"
          nodeColor={(node) => {
            const colors: Record<string, string> = {
              hypothesis: "hsl(239 84% 67%)",
              code_gen: "hsl(174 66% 45%)",
              simulator: "hsl(38 92% 50%)",
              analyzer: "hsl(142 71% 45%)",
              paper_writer: "hsl(0 62% 50%)",
            };
            return colors[node.type as string] || "hsl(var(--muted))";
          }}
          maskColor="hsl(var(--background) / 0.8)"
        />

        {/* Top-right: add node hint */}
        <Panel position="top-right" className="bg-card/90 rounded-lg border border-border px-3 py-2 text-xs text-muted-foreground backdrop-blur-sm">
          Drag nodes from the sidebar · Connect by dragging between handles
        </Panel>
      </ReactFlow>
    </div>
  );
}
