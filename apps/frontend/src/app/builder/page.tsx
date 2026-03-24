"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  BookOpen,
  Code2,
  FlaskConical,
  Microscope,
  FileText,
  Plus,
  Save,
  Play,
  ChevronLeft,
  Settings,
  GitBranch,
  Brain,
  Layers,
} from "lucide-react";
import { PipelineCanvas } from "@/components/builder/canvas";
import { NodeSidebar } from "@/components/builder/sidebar";
import { NodeConfigPanel } from "@/components/builder/config-panel";
import { Button } from "@/components/ui/button";
import { useBuilderStore } from "@/stores/builder";
import { pipelinesApi } from "@/lib/api";
import { useToast } from "@/hooks/use-toast";
import { cn } from "@/lib/utils";

const NODE_TYPES = [
  {
    type: "hypothesis",
    label: "Hypothesis Researcher",
    description: "Literature search, gap analysis, hypothesis generation",
    icon: BookOpen,
    color: "text-indigo-400 bg-indigo-400/10",
  },
  {
    type: "code_gen",
    label: "Code Generator",
    description: "Production code with tests, type hints, Dockerfile",
    icon: Code2,
    color: "text-teal-400 bg-teal-400/10",
  },
  {
    type: "simulator",
    label: "Physics Simulator",
    description: "PyTorch, Qiskit, LAMMPS in sandboxed Docker",
    icon: FlaskConical,
    color: "text-amber-400 bg-amber-400/10",
  },
  {
    type: "analyzer",
    label: "Results Analyzer",
    description: "Statistics, uncertainty quantification, ablation",
    icon: Microscope,
    color: "text-emerald-400 bg-emerald-400/10",
  },
  {
    type: "paper_writer",
    label: "Paper Writer",
    description: "LaTeX manuscript, figures, BibTeX, arXiv-ready",
    icon: FileText,
    color: "text-rose-400 bg-rose-400/10",
  },
] as const;

export default function BuilderPage() {
  const router = useRouter();
  const { toast } = useToast();
  const {
    nodes,
    edges,
    pipelineId,
    pipelineName,
    isDirty,
    isPanelOpen,
    panelContent,
    isRunning,
    addNode,
    setPipeline,
    markClean,
    reset,
  } = useBuilderStore();

  const [isSaving, setIsSaving] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const handleAddNode = useCallback(
    (type: string) => {
      const config = NODE_TYPES.find((n) => n.type === type);
      if (!config) return;

      const newNode = {
        id: `${type}-${Date.now()}`,
        type,
        position: { x: 250 + Math.random() * 100, y: 100 + nodes.length * 120 },
        data: {
          nodeType: type,
          label: config.label,
          description: config.description,
          status: "pending",
          config: {},
        },
      };
      addNode(newNode);
    },
    [addNode, nodes.length],
  );

  const handleSave = useCallback(async () => {
    if (!pipelineId) {
      // Create pipeline first
      try {
        setIsSaving(true);
        const graph = { nodes, edges };
        const result = await pipelinesApi.create({
          name: pipelineName,
          graph_definition: graph as never,
        });
        setPipeline(result.item.id, result.item.name, result.item.description || "");
        toast({ title: "Pipeline saved", description: "Your pipeline has been saved." });
        markClean();
      } catch (e) {
        toast({
          title: "Save failed",
          description: String(e),
          variant: "destructive",
        });
      } finally {
        setIsSaving(false);
      }
    } else {
      // Update existing
      try {
        setIsSaving(true);
        await pipelinesApi.update(pipelineId, {
          graph_definition: { nodes, edges } as never,
        });
        toast({ title: "Pipeline saved", description: "Changes saved." });
        markClean();
      } catch (e) {
        toast({ title: "Save failed", description: String(e), variant: "destructive" });
      } finally {
        setIsSaving(false);
      }
    }
  }, [pipelineId, pipelineName, nodes, edges, setPipeline, markClean, toast]);

  const handleRun = useCallback(async () => {
    if (!pipelineId) {
      toast({ title: "Save first", description: "Please save the pipeline before running.", variant: "destructive" });
      return;
    }
    toast({ title: "Starting pipeline run…", description: "This will run asynchronously in the background." });
    try {
      const result = await pipelinesApi.createRun(pipelineId, {
        prompt: `Run pipeline: ${pipelineName}`,
      });
      toast({ title: "Pipeline started", description: `Run ID: ${result.item.id}` });
      router.push(`/pipelines/${pipelineId}/runs/${result.item.id}`);
    } catch (e) {
      toast({ title: "Run failed", description: String(e), variant: "destructive" });
    }
  }, [pipelineId, pipelineName, router, toast]);

  return (
    <div className="flex h-screen flex-col overflow-hidden">
      {/* Top bar */}
      <header className="flex h-14 shrink-0 items-center justify-between border-b border-border bg-card/80 px-4 backdrop-blur-sm">
        <div className="flex items-center gap-3">
          <Link href="/" className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors">
            <ChevronLeft className="h-4 w-4" />
          </Link>
          <div className="flex items-center gap-2">
            <Brain className="h-5 w-5 text-primary" />
            <span className="font-semibold text-sm">{pipelineName || "Pipeline Builder"}</span>
            {isDirty && (
              <span className="h-2 w-2 rounded-full bg-amber-400" title="Unsaved changes" />
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setSidebarOpen((v) => !v)}
            className={cn(sidebarOpen && "bg-muted")}
          >
            <Layers className="h-4 w-4" />
            {sidebarOpen ? "Hide" : "Show"} Nodes
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={handleSave}
            loading={isSaving}
            disabled={!isDirty}
          >
            <Save className="h-4 w-4" />
            Save
          </Button>

          <Button
            size="sm"
            onClick={handleRun}
            disabled={isRunning || nodes.length === 0}
          >
            <Play className="h-4 w-4" />
            Run Pipeline
          </Button>
        </div>
      </header>

      {/* Main content */}
      <div className="flex flex-1 overflow-hidden">
        {/* Node sidebar */}
        {sidebarOpen && (
          <NodeSidebar nodeTypes={NODE_TYPES} onAddNode={handleAddNode} />
        )}

        {/* Canvas */}
        <div className="flex-1 overflow-hidden">
          <PipelineCanvas />
        </div>

        {/* Config panel */}
        {isPanelOpen && panelContent === "node-config" && (
          <NodeConfigPanel />
        )}
      </div>
    </div>
  );
}
