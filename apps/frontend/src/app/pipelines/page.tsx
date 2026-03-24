"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Plus,
  Search,
  Filter,
  LineChart,
  Clock,
  CheckCircle2,
  XCircle,
  Loader2,
  Brain,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { pipelinesApi } from "@/lib/api";
import { formatDateTime, cn } from "@/lib/utils";
import type { PipelineRead } from "@/types/api";

const STATUS_CONFIG: Record<string, { icon: React.ReactNode; color: string; label: string }> = {
  draft: { icon: null, color: "text-muted-foreground", label: "Draft" },
  running: {
    icon: <Loader2 className="h-3 w-3 animate-spin" />,
    color: "text-amber-500",
    label: "Running",
  },
  completed: {
    icon: <CheckCircle2 className="h-3 w-3" />,
    color: "text-emerald-500",
    label: "Completed",
  },
  failed: {
    icon: <XCircle className="h-3 w-3" />,
    color: "text-destructive",
    label: "Failed",
  },
  paused: { icon: null, color: "text-blue-400", label: "Paused" },
};

export default function PipelinesPage() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [pipelines, setPipelines] = useState<PipelineRead[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [statusFilter, setStatusFilter] = useState<string | null>(null);

  const pageSize = 12;
  const pages = Math.ceil(total / pageSize);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    pipelinesApi
      .list({ page, page_size: pageSize, search: search || undefined, status: statusFilter || undefined })
      .then((res) => {
        if (!cancelled) {
          setPipelines(res.items);
          setTotal(res.total);
          setLoading(false);
        }
      })
      .catch(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [page, search, statusFilter]);

  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <Brain className="h-6 w-6 text-primary" />
            <span className="font-semibold">Pipelines</span>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/studio" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Studio
            </Link>
            <Link href="/builder" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Builder
            </Link>
            <Button size="sm" asChild>
              <Link href="/studio">
                <Plus className="h-4 w-4" />
                New Pipeline
              </Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          {/* Filters */}
          <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-3">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <input
                  type="text"
                  placeholder="Search pipelines…"
                  value={search}
                  onChange={(e) => { setSearch(e.target.value); setPage(1); }}
                  className="h-9 w-64 rounded-lg border border-input bg-background pl-9 pr-3 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
              <select
                value={statusFilter || ""}
                onChange={(e) => { setStatusFilter(e.target.value || null); setPage(1); }}
                className="h-9 rounded-lg border border-input bg-background px-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              >
                <option value="">All statuses</option>
                <option value="draft">Draft</option>
                <option value="running">Running</option>
                <option value="completed">Completed</option>
                <option value="failed">Failed</option>
              </select>
            </div>

            <p className="text-sm text-muted-foreground">
              {total} pipeline{total !== 1 ? "s" : ""}
            </p>
          </div>

          {/* Loading */}
          {loading && (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="shimmer rounded-xl border border-border bg-card p-5 h-32" />
              ))}
            </div>
          )}

          {/* Empty */}
          {!loading && pipelines.length === 0 && (
            <div className="flex flex-col items-center justify-center py-20 text-center">
              <Brain className="h-12 w-12 text-muted-foreground/30" />
              <h3 className="mt-4 font-semibold">No pipelines found</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                {search ? "Try a different search term" : "Create your first pipeline from the Studio"}
              </p>
              <Button className="mt-4" asChild>
                <Link href="/studio">
                  <Plus className="h-4 w-4" />
                  New Pipeline
                </Link>
              </Button>
            </div>
          )}

          {/* Pipeline grid */}
          {!loading && pipelines.length > 0 && (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {pipelines.map((pipeline) => {
                const status = STATUS_CONFIG[pipeline.status] || STATUS_CONFIG.draft;
                return (
                  <Link
                    key={pipeline.id}
                    href={`/pipelines/${pipeline.id}`}
                    className="group rounded-xl border border-border bg-card p-5 shadow-sm transition-all hover:border-primary/30 hover:shadow-md"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-2">
                        {status.icon && (
                          <span className={cn("flex items-center gap-1", status.color)}>
                            {status.icon}
                          </span>
                        )}
                        <span className={cn("text-xs font-medium", status.color)}>
                          {status.label}
                        </span>
                      </div>
                      <LineChart className="h-4 w-4 text-muted-foreground transition-transform group-hover:text-primary" />
                    </div>
                    <h3 className="mt-3 font-semibold text-sm group-hover:text-primary transition-colors line-clamp-1">
                      {pipeline.name}
                    </h3>
                    {pipeline.description && (
                      <p className="mt-1 text-xs text-muted-foreground line-clamp-2">
                        {pipeline.description}
                      </p>
                    )}
                    <div className="mt-3 flex items-center gap-1 text-xs text-muted-foreground">
                      <Clock className="h-3 w-3" />
                      {formatDateTime(pipeline.updated_at || pipeline.created_at)}
                    </div>
                  </Link>
                );
              })}
            </div>
          )}

          {/* Pagination */}
          {!loading && pages > 1 && (
            <div className="mt-8 flex items-center justify-center gap-2">
              <Button
                variant="outline"
                size="icon-sm"
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
              >
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <span className="px-3 text-sm text-muted-foreground">
                Page {page} of {pages}
              </span>
              <Button
                variant="outline"
                size="icon-sm"
                onClick={() => setPage((p) => Math.min(pages, p + 1))}
                disabled={page >= pages}
              >
                <ChevronRight className="h-4 w-4" />
              </Button>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
