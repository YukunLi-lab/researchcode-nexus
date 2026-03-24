"use client";

import type { NodeProps } from "@xyflow/react";
import { BookOpen } from "lucide-react";
import { BaseAgentNode } from "./base-node";

interface HypothesisNodeData {
  label?: string;
  status?: string;
  description?: string;
  [key: string]: unknown;
}

export function HypothesisNode(props: NodeProps) {
  return (
    <BaseAgentNode
      {...props}
      data={
        {
          ...(props.data as HypothesisNodeData),
          label: (props.data as HypothesisNodeData).label || "Hypothesis Researcher",
          description: "Search literature · Identify gaps · Generate hypotheses",
          icon: <BookOpen className="h-4 w-4 text-indigo-400" />,
        } as HypothesisNodeData
      }
    />
  );
}
