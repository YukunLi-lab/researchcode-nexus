"use client";

import { X, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useBuilderStore, selectSelectedNode } from "@/stores/builder";
import { cn } from "@/lib/utils";

const STATUS_OPTIONS = [
  { value: "pending", label: "Pending" },
  { value: "running", label: "Running" },
  { value: "completed", label: "Completed" },
  { value: "failed", label: "Failed" },
  { value: "skipped", label: "Skipped" },
];

export function NodeConfigPanel() {
  const { selectedNodeId, nodes, updateNodeData, removeNode, closePanel, selectNode } =
    useBuilderStore();

  const selectedNode = nodes.find((n) => n.id === selectedNodeId);

  if (!selectedNode) return null;

  const nodeData = selectedNode.data as Record<string, unknown>;
  const nodeType = (selectedNode.type as string) || (nodeData?.nodeType as string) || "unknown";

  const handleDelete = () => {
    removeNode(selectedNode.id);
    closePanel();
  };

  const handleClose = () => {
    closePanel();
    selectNode(null);
  };

  return (
    <aside className="flex w-80 shrink-0 flex-col border-l border-border bg-card">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold">Configure Node</h2>
          <p className="mt-0.5 text-xs text-muted-foreground capitalize">
            {nodeType.replace("_", " ")}
          </p>
        </div>
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="icon-sm" onClick={handleDelete} className="text-destructive hover:text-destructive">
            <Trash2 className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon-sm" onClick={handleClose}>
            <X className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <Tabs defaultValue="general" className="flex-1 flex flex-col overflow-hidden">
        <TabsList className="mx-4 mt-3 w-auto">
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="config">Config</TabsTrigger>
          <TabsTrigger value="io">I/O Ports</TabsTrigger>
        </TabsList>

        <div className="flex-1 overflow-y-auto p-4">
          <TabsContent value="general" className="mt-0 space-y-4">
            {/* Label */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">Label</label>
              <input
                type="text"
                value={(nodeData?.label as string) || ""}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, { label: e.target.value })
                }
                className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>

            {/* Description */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">Description</label>
              <textarea
                value={(nodeData?.description as string) || ""}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, { description: e.target.value })
                }
                rows={3}
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring resize-none"
              />
            </div>

            {/* Status */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">Status</label>
              <select
                value={(nodeData?.status as string) || "pending"}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, { status: e.target.value })
                }
                className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              >
                {STATUS_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Condition */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">
                Execution Condition
              </label>
              <input
                type="text"
                value={(nodeData?.condition as string) || ""}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, { condition: e.target.value })
                }
                placeholder="e.g., previous.success == true"
                className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm font-mono placeholder:text-muted-foreground/50 focus:outline-none focus:ring-2 focus:ring-ring"
              />
              <p className="text-xs text-muted-foreground">
                JavaScript expression to evaluate before running this node.
              </p>
            </div>
          </TabsContent>

          <TabsContent value="config" className="mt-0 space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">
                Node Configuration (JSON)
              </label>
              <textarea
                value={JSON.stringify(nodeData?.config || {}, null, 2)}
                onChange={(e) => {
                  try {
                    const parsed = JSON.parse(e.target.value);
                    updateNodeData(selectedNode.id, { config: parsed });
                  } catch {
                    // Invalid JSON — don't update
                  }
                }}
                rows={12}
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-ring resize-none"
              />
            </div>
          </TabsContent>

          <TabsContent value="io" className="mt-0 space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">Input Ports</label>
              <div className="rounded-md border border-border p-3 space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">from_hypothesis</span>
                  <span className="rounded bg-muted px-1.5 py-0.5 text-muted-foreground">any</span>
                </div>
                <button className="w-full text-left text-xs text-primary hover:underline">
                  + Add input port
                </button>
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-medium text-muted-foreground">Output Ports</label>
              <div className="rounded-md border border-border p-3 space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">result</span>
                  <span className="rounded bg-muted px-1.5 py-0.5 text-muted-foreground">any</span>
                </div>
                <button className="w-full text-left text-xs text-primary hover:underline">
                  + Add output port
                </button>
              </div>
            </div>
          </TabsContent>
        </div>
      </Tabs>
    </aside>
  );
}
