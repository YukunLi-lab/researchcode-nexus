"use client";

import { Plus, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface NodeTypeConfig {
  type: string;
  label: string;
  description: string;
  icon: React.ComponentType<{ className?: string }>;
  color: string;
}

interface NodeSidebarProps {
  nodeTypes: readonly NodeTypeConfig[];
  onAddNode: (type: string) => void;
}

export function NodeSidebar({ nodeTypes, onAddNode }: NodeSidebarProps) {
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-border bg-card">
      {/* Header */}
      <div className="border-b border-border px-4 py-3">
        <h2 className="text-sm font-semibold">Agent Nodes</h2>
        <p className="mt-0.5 text-xs text-muted-foreground">
          Click to add to canvas
        </p>
      </div>

      {/* Search */}
      <div className="border-b border-border px-3 py-2">
        <div className="relative">
          <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search nodes…"
            className="h-8 w-full rounded-md border border-input bg-background pl-8 pr-3 text-xs placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
          />
        </div>
      </div>

      {/* Node list */}
      <div className="flex-1 overflow-y-auto p-2">
        <div className="space-y-1.5">
          {nodeTypes.map((node) => {
            const Icon = node.icon;
            return (
              <button
                key={node.type}
                onClick={() => onAddNode(node.type)}
                className={cn(
                  "group flex w-full items-start gap-3 rounded-lg border border-transparent p-3 text-left text-sm transition-all hover:border-border hover:bg-muted/50",
                )}
              >
                <div className={cn("mt-0.5 rounded-md p-1.5 shrink-0", node.color)}>
                  <Icon className="h-4 w-4" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="font-medium text-xs group-hover:text-primary transition-colors">
                    {node.label}
                  </div>
                  <div className="mt-0.5 text-xs text-muted-foreground leading-snug line-clamp-2">
                    {node.description}
                  </div>
                </div>
                <Plus className="h-4 w-4 shrink-0 translate-x-1 opacity-0 transition-all group-hover:translate-x-0 group-hover:opacity-100 text-primary mt-1" />
              </button>
            );
          })}
        </div>
      </div>

      {/* Help */}
      <div className="border-t border-border p-3">
        <div className="rounded-lg bg-muted/50 p-3">
          <p className="text-xs text-muted-foreground">
            <strong className="text-foreground">Tip:</strong> Connect nodes by dragging
            from the right handle of one node to the left handle of another.
          </p>
        </div>
      </div>
    </aside>
  );
}
