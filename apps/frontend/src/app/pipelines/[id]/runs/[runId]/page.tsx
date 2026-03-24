"use client";

import { useEffect, useState, use } from "react";
import Link from "next/link";
import {
  ChevronLeft,
  CheckCircle2,
  XCircle,
  Loader2,
  Clock,
  ArrowRight,
  Brain,
  Code2,
  FlaskConical,
  Microscope,
  FileText,
  Terminal,
  BookOpen,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { pipelinesApi } from "@/lib/api";
import { formatDateTime, formatDuration, cn } from "@/lib/utils";
import type { PipelineRunRead } from "@/types/api";

const STATUS_CONFIG: Record<string, { icon: React.ReactNode; color: string; bg: string }> = {
  pending: { icon: null, color: "text-muted-foreground", bg: "bg-muted" },
  running: { icon: <Loader2 className="h-4 w-4 animate-spin" />, color: "text-amber-500", bg: "bg-amber-500/10" },
  completed: { icon: <CheckCircle2 className="h-4 w-4" />, color: "text-emerald-500", bg: "bg-emerald-500/10" },
  failed: { icon: <XCircle className="h-4 w-4" />, color: "text-destructive", bg: "bg-destructive/10" },
};

const NODE_ICONS: Record<string, React.ReactNode> = {
  hypothesis: <BookOpen className="h-4 w-4 text-indigo-400" />,
  code_gen: <Code2 className="h-4 w-4 text-teal-400" />,
  simulator: <FlaskConical className="h-4 w-4 text-amber-400" />,
  analyzer: <Microscope className="h-4 w-4 text-emerald-400" />,
  paper_writer: <FileText className="h-4 w-4 text-rose-400" />,
};

const NODE_TYPE_LABELS: Record<string, string> = {
  hypothesis: "Hypothesis Researcher",
  code_gen: "Code Generator",
  simulator: "Physics Simulator",
  analyzer: "Results Analyzer",
  paper_writer: "Paper Writer",
};

export default function PipelineRunPage({
  params,
}: {
  params: Promise<{ id: string; runId: string }>;
}) {
  const { id, runId } = use(params);
  const [run, setRun] = useState<PipelineRunRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    pipelinesApi
      .getRun(id, runId)
      .then((r) => { setRun(r); setLoading(false); })
      .catch((e) => { setError(String(e)); setLoading(false); });
  }, [id, runId]);

  if (loading) {
    return (
      <div className="min-h-screen">
        <div className="shimmer h-14 border-b border-border" />
        <div className="p-8">
          <div className="shimmer h-8 w-64 rounded-lg mb-6" />
          <div className="shimmer h-48 rounded-xl" />
        </div>
      </div>
    );
  }

  if (error || !run) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center">
        <XCircle className="h-12 w-12 text-destructive mb-4" />
        <h2 className="text-xl font-semibold">Run not found</h2>
        <Button className="mt-4" asChild>
          <Link href={`/pipelines/${id}`}>Back</Link>
        </Button>
      </div>
    );
  }

  const status = STATUS_CONFIG[run.status] || STATUS_CONFIG.pending;

  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <Link href={`/pipelines/${id}`} className="text-muted-foreground hover:text-foreground">
              <ChevronLeft className="h-4 w-4" />
            </Link>
            <Brain className="h-5 w-5 text-primary" />
            <div>
              <span className="font-semibold text-sm">Run {runId.slice(0, 8)}</span>
              <span className="ml-2 text-xs text-muted-foreground">
                {formatDateTime(run.started_at || new Date().toISOString())}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className={cn("flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium", status.bg, status.color)}>
              {status.icon}
              {run.status}
            </span>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          {/* Metrics bar */}
          <div className="mb-6 flex flex-wrap gap-6 rounded-xl border border-border bg-card p-5">
            {run.started_at && (
              <div className="flex items-center gap-2 text-sm">
                <Clock className="h-4 w-4 text-muted-foreground" />
                <span className="text-muted-foreground">Started: </span>
                <span>{formatDateTime(run.started_at)}</span>
              </div>
            )}
            {run.completed_at && run.started_at && (
              <div className="flex items-center gap-2 text-sm">
                <Clock className="h-4 w-4 text-muted-foreground" />
                <span className="text-muted-foreground">Duration: </span>
                <span>
                  {formatDuration(
                    (new Date(run.completed_at).getTime() - new Date(run.started_at).getTime()) / 1000,
                  )}
                </span>
              </div>
            )}
            {run.cpu_seconds && (
              <div className="text-sm">
                <span className="text-muted-foreground">CPU: </span>
                <span>{formatDuration(run.cpu_seconds)}</span>
              </div>
            )}
            {run.memory_mb_max && (
              <div className="text-sm">
                <span className="text-muted-foreground">Peak Memory: </span>
                <span>{run.memory_mb_max.toFixed(1)} MB</span>
              </div>
            )}
          </div>

          {/* Node runs */}
          <Tabs defaultValue="overview" className="space-y-6">
            <TabsList>
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="nodes">
                Node Results ({run.node_runs?.length || 0})
              </TabsTrigger>
              <TabsTrigger value="artifacts">
                Artifacts ({run.artifacts?.length || 0})
              </TabsTrigger>
              <TabsTrigger value="prompt">Prompt</TabsTrigger>
            </TabsList>

            {/* Overview */}
            <TabsContent value="overview">
              <div className="rounded-xl border border-border bg-card p-6">
                <h3 className="mb-4 font-semibold">Pipeline Summary</h3>
                {run.result_summary ? (
                  <pre className="overflow-x-auto text-xs font-mono text-muted-foreground">
                    {JSON.stringify(run.result_summary, null, 2)}
                  </pre>
                ) : (
                  <p className="text-sm text-muted-foreground">No summary available yet.</p>
                )}

                {run.error_message && (
                  <div className="mt-4 rounded-lg border border-destructive/50 bg-destructive/5 p-4">
                    <div className="flex items-center gap-2 text-destructive font-medium">
                      <XCircle className="h-4 w-4" />
                      Error
                    </div>
                    <p className="mt-2 text-sm text-destructive/80">{run.error_message}</p>
                  </div>
                )}
              </div>
            </TabsContent>

            {/* Node Results */}
            <TabsContent value="nodes">
              {!run.node_runs || run.node_runs.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <Terminal className="h-10 w-10 text-muted-foreground/30" />
                  <h3 className="mt-3 font-semibold">No node results yet</h3>
                </div>
              ) : (
                <div className="space-y-4">
                  {run.node_runs.map((nodeRun) => {
                    const s = STATUS_CONFIG[nodeRun.status] || STATUS_CONFIG.pending;
                    return (
                      <div key={nodeRun.id} className="rounded-xl border border-border bg-card p-5">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-muted">
                              {NODE_ICONS[nodeRun.node_id.split("-")[0]] || <Brain className="h-4 w-4" />}
                            </div>
                            <div>
                              <div className="font-medium text-sm capitalize">
                                {NODE_TYPE_LABELS[nodeRun.node_id.split("-")[0]] || nodeRun.node_id}
                              </div>
                              <div className="text-xs text-muted-foreground font-mono">
                                {nodeRun.node_id}
                              </div>
                            </div>
                          </div>
                          <span className={cn("flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium", s.bg, s.color)}>
                            {s.icon}
                            {nodeRun.status}
                          </span>
                        </div>

                        {nodeRun.output && (
                          <div className="mt-4">
                            <details className="cursor-pointer">
                              <summary className="text-xs text-muted-foreground hover:text-foreground">
                                View output ({Object.keys(nodeRun.output).length} fields)
                              </summary>
                              <pre className="mt-2 max-h-64 overflow-auto rounded-lg bg-muted p-3 text-xs font-mono">
                                {JSON.stringify(nodeRun.output, null, 2)}
                              </pre>
                            </details>
                          </div>
                        )}

                        {nodeRun.error_message && (
                          <div className="mt-3 rounded-md border border-destructive/30 bg-destructive/5 p-3">
                            <p className="text-xs text-destructive">{nodeRun.error_message}</p>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </TabsContent>

            {/* Artifacts */}
            <TabsContent value="artifacts">
              {!run.artifacts || run.artifacts.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <FileText className="h-10 w-10 text-muted-foreground/30" />
                  <h3 className="mt-3 font-semibold">No artifacts yet</h3>
                </div>
              ) : (
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {run.artifacts.map((artifact) => (
                    <div key={artifact.id} className="rounded-xl border border-border bg-card p-4">
                      <div className="flex items-center justify-between">
                        <span className="rounded bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">
                          {artifact.artifact_type}
                        </span>
                        {artifact.size_bytes && (
                          <span className="text-xs text-muted-foreground">
                            {(artifact.size_bytes / 1024).toFixed(1)} KB
                          </span>
                        )}
                      </div>
                      <h4 className="mt-2 font-medium text-sm">{artifact.name}</h4>
                      {artifact.description && (
                        <p className="mt-1 text-xs text-muted-foreground line-clamp-2">
                          {artifact.description}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </TabsContent>

            {/* Prompt */}
            <TabsContent value="prompt">
              {run.prompt_snapshot ? (
                <div className="rounded-xl border border-border bg-card p-5">
                  <pre className="whitespace-pre-wrap text-sm">{run.prompt_snapshot}</pre>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No prompt snapshot available.</p>
              )}
            </TabsContent>
          </Tabs>
        </div>
      </main>
    </div>
  );
}
