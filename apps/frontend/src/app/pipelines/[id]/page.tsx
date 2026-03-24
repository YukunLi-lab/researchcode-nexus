"use client";

import { useEffect, useState, use } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ChevronLeft,
  Play,
  GitBranch,
  Clock,
  CheckCircle2,
  XCircle,
  Loader2,
  Brain,
  LineChart,
  Settings,
  FileText,
  Download,
  ArrowRight,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { pipelinesApi } from "@/lib/api";
import { formatDateTime, formatDuration, cn } from "@/lib/utils";
import type { PipelineDetailRead, PipelineRunSummary } from "@/types/api";

const STATUS_CONFIG: Record<string, { icon: React.ReactNode; color: string; bg: string }> = {
  pending: { icon: null, color: "text-muted-foreground", bg: "bg-muted" },
  running: { icon: <Loader2 className="h-3 w-3 animate-spin" />, color: "text-amber-500", bg: "bg-amber-500/10" },
  completed: { icon: <CheckCircle2 className="h-3 w-3" />, color: "text-emerald-500", bg: "bg-emerald-500/10" },
  failed: { icon: <XCircle className="h-3 w-3" />, color: "text-destructive", bg: "bg-destructive/10" },
  cancelled: { icon: null, color: "text-muted-foreground", bg: "bg-muted" },
};

const NODE_TYPE_SHORT: Record<string, string> = {
  hypothesis: "HYP",
  code_gen: "GEN",
  simulator: "SIM",
  analyzer: "ANL",
  paper_writer: "PPR",
};

export default function PipelineDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const router = useRouter();
  const [pipeline, setPipeline] = useState<PipelineDetailRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    pipelinesApi
      .get(id)
      .then((p) => { setPipeline(p); setLoading(false); })
      .catch((e) => { setError(String(e)); setLoading(false); });
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col">
        <header className="h-14 border-b border-border bg-card" />
        <main className="flex-1 p-8">
          <div className="shimmer h-8 w-64 rounded-lg mb-6" />
          <div className="shimmer h-48 rounded-xl" />
        </main>
      </div>
    );
  }

  if (error || !pipeline) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center">
        <XCircle className="h-12 w-12 text-destructive mb-4" />
        <h2 className="text-xl font-semibold">Pipeline not found</h2>
        <p className="mt-2 text-muted-foreground">{error}</p>
        <Button className="mt-4" asChild>
          <Link href="/pipelines">Back to Pipelines</Link>
        </Button>
      </div>
    );
  }

  const latestRun = pipeline.runs?.[0];
  const latestStatus = latestRun?.status || pipeline.status;

  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <Link href="/pipelines" className="text-muted-foreground hover:text-foreground transition-colors">
              <ChevronLeft className="h-4 w-4" />
            </Link>
            <Brain className="h-5 w-5 text-primary" />
            <div>
              <span className="font-semibold text-sm">{pipeline.name}</span>
              {pipeline.description && (
                <span className="ml-2 text-xs text-muted-foreground line-clamp-1">
                  — {pipeline.description}
                </span>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" asChild>
              <Link href="/builder">Open Builder</Link>
            </Button>
            <Button size="sm" asChild>
              <Link href={`/studio?pipeline=${pipeline.id}`}>
                <Play className="h-4 w-4" />
                Run
              </Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          {/* Status banner */}
          <div className="mb-6 flex items-center justify-between rounded-xl border border-border bg-card p-5">
            <div>
              <div className="flex items-center gap-3">
                {(() => {
                  const s = STATUS_CONFIG[latestStatus] || STATUS_CONFIG.pending;
                  return (
                    <>
                      <span className={cn("flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium", s.bg, s.color)}>
                        {s.icon}
                        {latestStatus}
                      </span>
                      {latestRun?.started_at && (
                        <span className="flex items-center gap-1.5 text-sm text-muted-foreground">
                          <Clock className="h-3.5 w-3.5" />
                          Started {formatDateTime(latestRun.started_at)}
                        </span>
                      )}
                    </>
                  );
                })()}
              </div>

              {latestRun?.metrics && (
                <div className="mt-3 flex flex-wrap gap-4">
                  {latestRun.metrics.duration_seconds && (
                    <div className="text-xs">
                      <span className="text-muted-foreground">Duration: </span>
                      <span className="font-medium">{formatDuration(latestRun.metrics.duration_seconds as number)}</span>
                    </div>
                  )}
                  {latestRun.metrics.total_tokens && (
                    <div className="text-xs">
                      <span className="text-muted-foreground">Tokens: </span>
                      <span className="font-medium">{(latestRun.metrics.total_tokens as number).toLocaleString()}</span>
                    </div>
                  )}
                  {latestRun.metrics.error && (
                    <div className="text-xs text-destructive">
                      Error: {String(latestRun.metrics.error)}
                    </div>
                  )}
                </div>
              )}
            </div>

            {latestRun && (
              <div className="flex gap-2">
                <Button variant="outline" size="sm" asChild>
                  <Link href={`/pipelines/${id}/runs/${latestRun.id}`}>
                    <LineChart className="h-4 w-4" />
                    View Run
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </Button>
              </div>
            )}
          </div>

          {/* Tabs */}
          <Tabs defaultValue="runs" className="space-y-6">
            <TabsList>
              <TabsTrigger value="runs">Runs ({pipeline.runs?.length || 0})</TabsTrigger>
              <TabsTrigger value="nodes">Nodes ({pipeline.nodes?.length || 0})</TabsTrigger>
              <TabsTrigger value="artifacts">Artifacts</TabsTrigger>
              <TabsTrigger value="settings">Settings</TabsTrigger>
            </TabsList>

            {/* Runs tab */}
            <TabsContent value="runs">
              {!pipeline.runs || pipeline.runs.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <GitBranch className="h-10 w-10 text-muted-foreground/30" />
                  <h3 className="mt-3 font-semibold">No runs yet</h3>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Run the pipeline to see execution history here.
                  </p>
                  <Button className="mt-4" asChild>
                    <Link href={`/studio?pipeline=${id}`}>
                      <Play className="h-4 w-4" />
                      Run Pipeline
                    </Link>
                  </Button>
                </div>
              ) : (
                <div className="space-y-3">
                  {pipeline.runs.map((run) => {
                    const s = STATUS_CONFIG[run.status] || STATUS_CONFIG.pending;
                    return (
                      <Link
                        key={run.id}
                        href={`/pipelines/${id}/runs/${run.id}`}
                        className="group flex items-center justify-between rounded-lg border border-border bg-card p-4 transition-all hover:border-primary/30 hover:bg-muted/30"
                      >
                        <div className="flex items-center gap-3">
                          <span className={cn("flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium", s.bg, s.color)}>
                            {s.icon}
                            {run.status}
                          </span>
                          <div>
                            <div className="font-medium text-sm">Run {run.id.slice(0, 8)}</div>
                            <div className="text-xs text-muted-foreground">
                              {run.started_at && `Started ${formatDateTime(run.started_at)}`}
                              {run.completed_at && ` · Completed ${formatDateTime(run.completed_at)}`}
                            </div>
                          </div>
                        </div>
                        <ArrowRight className="h-4 w-4 text-muted-foreground transition-transform group-hover:translate-x-1" />
                      </Link>
                    );
                  })}
                </div>
              )}
            </TabsContent>

            {/* Nodes tab */}
            <TabsContent value="nodes">
              {!pipeline.nodes || pipeline.nodes.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <Brain className="h-10 w-10 text-muted-foreground/30" />
                  <h3 className="mt-3 font-semibold">No nodes in this pipeline</h3>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Open the builder to add agent nodes.
                  </p>
                  <Button className="mt-4" asChild>
                    <Link href={`/builder?pipeline=${id}`}>Open Builder</Link>
                  </Button>
                </div>
              ) : (
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {pipeline.nodes.map((node) => {
                    const s = STATUS_CONFIG[node.status] || STATUS_CONFIG.pending;
                    return (
                      <div
                        key={node.id}
                        className="rounded-lg border border-border bg-card p-4"
                      >
                        <div className="flex items-center justify-between">
                          <span className="rounded bg-muted px-2 py-0.5 text-xs font-mono font-medium text-muted-foreground">
                            {NODE_TYPE_SHORT[node.node_type] || node.node_type}
                          </span>
                          <span className={cn("flex items-center gap-1 text-xs font-medium", s.color)}>
                            {s.icon}
                            {node.status}
                          </span>
                        </div>
                        <p className="mt-2 font-medium text-sm">{node.label}</p>
                        {node.last_output && (
                          <p className="mt-1 text-xs text-muted-foreground line-clamp-2">
                            {JSON.stringify(node.last_output).slice(0, 100)}…
                          </p>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </TabsContent>

            {/* Artifacts tab */}
            <TabsContent value="artifacts">
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <FileText className="h-10 w-10 text-muted-foreground/30" />
                <h3 className="mt-3 font-semibold">No artifacts yet</h3>
                <p className="mt-1 text-sm text-muted-foreground">
                  Artifacts are created when runs complete.
                </p>
              </div>
            </TabsContent>

            {/* Settings tab */}
            <TabsContent value="settings">
              <div className="rounded-lg border border-border bg-card p-6 space-y-4">
                <div>
                  <label className="text-xs font-medium text-muted-foreground">Pipeline Name</label>
                  <p className="mt-1 text-sm font-medium">{pipeline.name}</p>
                </div>
                {pipeline.description && (
                  <div>
                    <label className="text-xs font-medium text-muted-foreground">Description</label>
                    <p className="mt-1 text-sm">{pipeline.description}</p>
                  </div>
                )}
                <div>
                  <label className="text-xs font-medium text-muted-foreground">Pipeline ID</label>
                  <p className="mt-1 text-sm font-mono text-muted-foreground">{pipeline.id}</p>
                </div>
                {pipeline.github_repo_url && (
                  <div>
                    <label className="text-xs font-medium text-muted-foreground">GitHub Repository</label>
                    <p className="mt-1 text-sm">{pipeline.github_repo_url}</p>
                  </div>
                )}
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </main>
    </div>
  );
}
