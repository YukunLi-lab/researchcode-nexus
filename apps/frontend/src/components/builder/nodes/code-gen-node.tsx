"use client";

import type { NodeProps } from "@xyflow/react";
import { Code2 } from "lucide-react";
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

interface CodeGenNodeData {
  label?: string;
  status?: string;
  description?: string;
  [key: string]: unknown;
}

export function CodeGenNode(props: NodeProps) {
  return (
    <BaseAgentNode
      {...props}
      data={
        {
          ...(props.data as CodeGenNodeData),
          label: (props.data as CodeGenNodeData).label || "Code Generator",
          description: "Production code · Tests · Dockerfile · Type hints",
          icon: <Code2 className="h-4 w-4 text-teal-400" />,
        } as CodeGenNodeData
      }
    />
  );
}

interface SimulatorNodeData {
  label?: string;
  status?: string;
  description?: string;
  [key: string]: unknown;
}

export function SimulatorNode(props: NodeProps) {
  return (
    <BaseAgentNode
      {...props}
      data={
        {
          ...(props.data as SimulatorNodeData),
          label: (props.data as SimulatorNodeData).label || "Physics Simulator",
          description: "PyTorch · Qiskit · LAMMPS · Sandbox execution",
          icon: <FlaskConical className="h-4 w-4 text-amber-400" />,
        } as SimulatorNodeData
      }
    />
  );
}

interface AnalyzerNodeData {
  label?: string;
  status?: string;
  description?: string;
  [key: string]: unknown;
}

export function AnalyzerNode(props: NodeProps) {
  return (
    <BaseAgentNode
      {...props}
      data={
        {
          ...(props.data as AnalyzerNodeData),
          label: (props.data as AnalyzerNodeData).label || "Results Analyzer",
          description: "Statistics · UQ · Ablation · Visualizations",
          icon: <Microscope className="h-4 w-4 text-emerald-400" />,
        } as AnalyzerNodeData
      }
    />
  );
}

interface PaperWriterNodeData {
  label?: string;
  status?: string;
  description?: string;
  [key: string]: unknown;
}

export function PaperWriterNode(props: NodeProps) {
  return (
    <BaseAgentNode
      {...props}
      data={
        {
          ...(props.data as PaperWriterNodeData),
          label: (props.data as PaperWriterNodeData).label || "Paper Writer",
          description: "LaTeX · Figures · BibTeX · CITATION.cff · arXiv-ready",
          icon: <BookOpen className="h-4 w-4 text-rose-400" />,
        } as PaperWriterNodeData
      }
    />
  );
}
