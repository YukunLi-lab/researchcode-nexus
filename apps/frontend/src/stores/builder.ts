/**
 * ResearchCode Nexus — Builder Store (Zustand)
 *
 * Manages the state of the visual pipeline builder:
 * - Nodes (agent nodes on the canvas)
 * - Edges (connections between nodes)
 * - Selection state
 * - Pipeline metadata
 */

import { create } from "zustand";
import { devtools, subscribeWithSelector } from "zustand/middleware";
import type {
  AgentNodeRead,
  ReactFlowEdge,
  ReactFlowNode,
} from "@/types/api";

export type NodeType =
  | "hypothesis"
  | "code_gen"
  | "simulator"
  | "analyzer"
  | "paper_writer";

// =============================================================================
// Types
// =============================================================================

interface BuilderState {
  // Canvas state
  nodes: ReactFlowNode[];
  edges: ReactFlowEdge[];
  selectedNodeId: string | null;
  selectedEdgeId: string | null;

  // Pipeline metadata
  pipelineId: string | null;
  pipelineName: string;
  pipelineDescription: string;
  isDirty: boolean;

  // UI state
  isPanelOpen: boolean;
  panelContent: "node-config" | "node-details" | "pipeline-settings" | null;
  isRunning: boolean;
  zoom: number;

  // Collaboration
  collaborators: string[];
  activeUsers: { id: string; name: string; color: string }[];
}

interface BuilderActions {
  // Node management
  addNode: (node: ReactFlowNode) => void;
  removeNode: (nodeId: string) => void;
  updateNodeData: (nodeId: string, data: Partial<ReactFlowNode["data"]>) => void;
  updateNodePosition: (nodeId: string, position: { x: number; y: number }) => void;

  // Edge management
  addEdge: (edge: ReactFlowEdge) => void;
  removeEdge: (edgeId: string) => void;

  // Selection
  selectNode: (nodeId: string | null) => void;
  selectEdge: (edgeId: string | null) => void;
  clearSelection: () => void;

  // Pipeline
  setPipeline: (id: string, name: string, description?: string) => void;
  setPipelineName: (name: string) => void;
  setPipelineDescription: (description: string) => void;
  markClean: () => void;

  // Canvas
  setNodes: (nodes: ReactFlowNode[]) => void;
  setEdges: (edges: ReactFlowEdge[]) => void;
  onNodesChange: (changes: unknown[]) => void;
  onEdgesChange: (changes: unknown[]) => void;
  onConnect: (connection: unknown) => void;

  // UI
  openPanel: (content: BuilderState["panelContent"]) => void;
  closePanel: () => void;
  setRunning: (running: boolean) => void;
  setZoom: (zoom: number) => void;

  // Collaboration
  setCollaborators: (users: BuilderState["activeUsers"]) => void;
  addCollaborator: (user: BuilderState["activeUsers"][number]) => void;
  removeCollaborator: (userId: string) => void;

  // Persistence
  loadFromGraph: (graph: { nodes: ReactFlowNode[]; edges: ReactFlowEdge[] }) => void;
  reset: () => void;
}

const initialState: BuilderState = {
  nodes: [],
  edges: [],
  selectedNodeId: null,
  selectedEdgeId: null,
  pipelineId: null,
  pipelineName: "Untitled Pipeline",
  pipelineDescription: "",
  isDirty: false,
  isPanelOpen: false,
  panelContent: null,
  isRunning: false,
  zoom: 1,
  collaborators: [],
  activeUsers: [],
};

// =============================================================================
// Store
// =============================================================================

export const useBuilderStore = create<BuilderState & BuilderActions>()(
  devtools(
    subscribeWithSelector((set, get) => ({
      ...initialState,

      // ---- Nodes ----
      addNode: (node) =>
        set(
          (state) => ({ nodes: [...state.nodes, node], isDirty: true }),
          false,
          "addNode",
        ),

      removeNode: (nodeId) =>
        set(
          (state) => ({
            nodes: state.nodes.filter((n) => n.id !== nodeId),
            edges: state.edges.filter(
              (e) => e.source !== nodeId && e.target !== nodeId,
            ),
            selectedNodeId: state.selectedNodeId === nodeId ? null : state.selectedNodeId,
            isDirty: true,
          }),
          false,
          "removeNode",
        ),

      updateNodeData: (nodeId, data) =>
        set(
          (state) => ({
            nodes: state.nodes.map((n) =>
              n.id === nodeId ? { ...n, data: { ...n.data, ...data } } : n,
            ),
            isDirty: true,
          }),
          false,
          "updateNodeData",
        ),

      updateNodePosition: (nodeId, position) =>
        set(
          (state) => ({
            nodes: state.nodes.map((n) =>
              n.id === nodeId ? { ...n, position } : n,
            ),
            isDirty: true,
          }),
          false,
          "updateNodePosition",
        ),

      // ---- Edges ----
      addEdge: (edge) =>
        set(
          (state) => ({
            edges: [...state.edges, edge],
            isDirty: true,
          }),
          false,
          "addEdge",
        ),

      removeEdge: (edgeId) =>
        set(
          (state) => ({
            edges: state.edges.filter((e) => e.id !== edgeId),
            selectedEdgeId: state.selectedEdgeId === edgeId ? null : state.selectedEdgeId,
            isDirty: true,
          }),
          false,
          "removeEdge",
        ),

      // ---- Selection ----
      selectNode: (nodeId) => set({ selectedNodeId: nodeId, selectedEdgeId: null }),
      selectEdge: (edgeId) => set({ selectedEdgeId: edgeId, selectedNodeId: null }),
      clearSelection: () => set({ selectedNodeId: null, selectedEdgeId: null }),

      // ---- Pipeline ----
      setPipeline: (id, name, description = "") =>
        set({
          pipelineId: id,
          pipelineName: name,
          pipelineDescription: description,
          isDirty: false,
        }),

      setPipelineName: (name) =>
        set({ pipelineName: name, isDirty: true }, false, "setPipelineName"),

      setPipelineDescription: (description) =>
        set({ pipelineDescription: description, isDirty: true }, false, "setPipelineDescription"),

      markClean: () => set({ isDirty: false }, false, "markClean"),

      // ---- Canvas ----
      setNodes: (nodes) => set({ nodes }, false, "setNodes"),
      setEdges: (edges) => set({ edges }, false, "setEdges"),

      onNodesChange: (changes) => {
        // React Flow onNodesChange — apply changes to nodes
        set((state) => {
          let nodes = [...state.nodes];
          for (const change of changes as Record<string, unknown>[]) {
            if (change.type === "position" && change.position && change.id) {
              nodes = nodes.map((n) =>
                n.id === change.id
                  ? { ...n, position: change.position as { x: number; y: number } }
                  : n,
              );
            } else if (change.type === "remove" && change.id) {
              nodes = nodes.filter((n) => n.id !== change.id);
            }
          }
          return { nodes, isDirty: true };
        }, false, "onNodesChange");
      },

      onEdgesChange: (changes) => {
        set((state) => {
          let edges = [...state.edges];
          for (const change of changes as Record<string, unknown>[]) {
            if (change.type === "remove" && change.id) {
              edges = edges.filter((e) => e.id !== change.id);
            }
          }
          return { edges, isDirty: true };
        }, false, "onEdgesChange");
      },

      onConnect: (connection) => {
        const edge = {
          id: `e-${connection.source}-${connection.target}`,
          source: connection.source,
          target: connection.target,
          sourceHandle: connection.sourceHandle,
          targetHandle: connection.targetHandle,
          type: "default",
        };
        get().addEdge(edge);
      },

      // ---- UI ----
      openPanel: (content) => set({ isPanelOpen: true, panelContent: content }),
      closePanel: () => set({ isPanelOpen: false, panelContent: null }),
      setRunning: (running) => set({ isRunning: running }, false, "setRunning"),
      setZoom: (zoom) => set({ zoom }, false, "setZoom"),

      // ---- Collaboration ----
      setCollaborators: (users) => set({ activeUsers: users }, false, "setCollaborators"),
      addCollaborator: (user) =>
        set(
          (state) => ({
            activeUsers: [...state.activeUsers.filter((u) => u.id !== user.id), user],
          }),
          false,
          "addCollaborator",
        ),
      removeCollaborator: (userId) =>
        set(
          (state) => ({
            activeUsers: state.activeUsers.filter((u) => u.id !== userId),
          }),
          false,
          "removeCollaborator",
        ),

      // ---- Persistence ----
      loadFromGraph: (graph) =>
        set({
          nodes: graph.nodes,
          edges: graph.edges,
          isDirty: false,
        }),

      reset: () => set(initialState, false, "reset"),
    })),
    { name: "rcn-builder" },
  ),
);

// =============================================================================
// Selectors
// =============================================================================

export const selectSelectedNode = (state: BuilderState) =>
  state.nodes.find((n) => n.id === state.selectedNodeId);

export const selectNodesByType = (state: BuilderState, type: string) =>
  state.nodes.filter((n) => n.type === type);

export const selectNodeCount = (state: BuilderState) => state.nodes.length;

export const selectHasUnsavedChanges = (state: BuilderState) => state.isDirty;
