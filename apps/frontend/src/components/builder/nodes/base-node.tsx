"use client";

import { memo } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { cn } from "@/lib/utils";

interface BaseAgentNodeProps extends NodeProps {
  data: {
    label?: string;
    status?: string;
    description?: string;
    color?: string;
    icon?: React.ReactNode;
  };
}

const statusColors: Record<string, string> = {
  pending: "bg-muted text-muted-foreground",
  running: "bg-amber-500/20 text-amber-600 dark:text-amber-400",
  completed: "bg-emerald-500/20 text-emerald-600 dark:text-emerald-400",
  failed: "bg-destructive/20 text-destructive",
  waiting_approval: "bg-primary/20 text-primary",
};

function BaseAgentNode({
  data,
  selected,
  id,
}: BaseAgentNodeProps) {
  const statusClass = statusColors[data.status || "pending"];

  return (
    <div
      className={cn(
        "rounded-xl border-2 bg-card px-4 py-3 shadow-md transition-all min-w-[180px]",
        "border-border hover:border-primary/40",
        selected ? "border-primary shadow-lg shadow-primary/10 ring-2 ring-primary/20" : "",
      )}
    >
      {/* Top status bar */}
      <div className="mb-2 flex items-center justify-between">
        <div className="flex items-center gap-2">
          {data.icon}
          <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
            {id.replace("-node", "")}
          </span>
        </div>
        <span
          className={cn(
            "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide",
            statusClass,
          )}
        >
          {data.status === "running" && (
            <span className="relative flex h-1.5 w-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-current opacity-75" />
              <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-current" />
            </span>
          )}
          {data.status || "pending"}
        </span>
      </div>

      {/* Label */}
      <div className="font-medium text-sm text-foreground leading-tight">
        {data.label || "Unnamed Node"}
      </div>

      {/* Description */}
      {data.description && (
        <div className="mt-1 text-xs text-muted-foreground leading-snug line-clamp-2">
          {data.description}
        </div>
      )}

      {/* Handles */}
      <Handle
        type="target"
        position={Position.Left}
        className="!h-2.5 !w-2.5 !bg-primary !border-2 !border-card"
      />
      <Handle
        type="source"
        position={Position.Right}
        className="!h-2.5 !w-2.5 !bg-primary !border-2 !border-card"
      />
      <Handle
        type="target"
        position={Position.Top}
        id="top-target"
        className="!h-2 !w-2 !bg-secondary !border-2 !border-card"
      />
      <Handle
        type="source"
        position={Position.Bottom}
        id="bottom-source"
        className="!h-2 !w-2 !bg-secondary !border-2 !border-card"
      />
    </div>
  );
}

export const BaseAgentNodeMemo = memo(BaseAgentNode);
(BaseAgentNodeMemo as React.ComponentType).displayName = "BaseAgentNode";

export { BaseAgentNode };
