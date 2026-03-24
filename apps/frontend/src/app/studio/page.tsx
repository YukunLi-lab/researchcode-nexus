"use client";

import { useState, useCallback } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Brain,
  Play,
  Sparkles,
  ChevronRight,
  BookOpen,
  Code2,
  FlaskConical,
  Microscope,
  FileText,
  Zap,
  ArrowRight,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import { agentsApi, pipelinesApi } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { ResearchPrompt, AgentType } from "@/types/api";

const EXAMPLE_PROMPTS = [
  {
    title: "Equivariant Transformer for Molecular Dynamics",
    text: "Develop and rigorously validate an equivariant transformer architecture for ab-initio quantum molecular dynamics of water at 300K, including training, benchmarking against DFT, uncertainty quantification, and ready-to-submit arXiv paper.",
  },
  {
    title: "Quantum Circuit Optimization with RL",
    text: "Design a reinforcement learning agent to optimize quantum circuit compilation for IBM Quantum hardware, achieving >99% gate fidelity with minimum circuit depth. Include training on Qiskit primitives and evaluation on real hardware.",
  },
  {
    title: "Symbolic Regression for Physics Discovery",
    text: "Use transformer-based symbolic regression to discover new constitutive laws from molecular dynamics trajectory data of Lennard-Jones fluids. Compare discovered equations against established analytical forms.",
  },
];

const AGENT_ICONS: Record<string, React.ReactNode> = {
  hypothesis: <BookOpen className="h-5 w-5 text-indigo-400" />,
  code_gen: <Code2 className="h-5 w-5 text-teal-400" />,
  simulator: <FlaskConical className="h-5 w-5 text-amber-400" />,
  analyzer: <Microscope className="h-5 w-5 text-emerald-400" />,
  paper_writer: <FileText className="h-5 w-5 text-rose-400" />,
};

const AGENT_LABELS: Record<string, string> = {
  hypothesis: "Hypothesis Researcher",
  code_gen: "Code Generator",
  simulator: "Physics Simulator",
  analyzer: "Results Analyzer",
  paper_writer: "Paper Writer",
};

type Stage = "idle" | "parsing" | "generating_graph" | "creating_pipeline" | "running" | "done" | "error";

export default function StudioPage() {
  const router = useRouter();
  const { toast } = useToast();

  const [prompt, setPrompt] = useState("");
  const [stage, setStage] = useState<Stage>("idle");
  const [parsedPrompt, setParsedPrompt] = useState<ResearchPrompt | null>(null);
  const [pipelineId, setPipelineId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleExampleClick = useCallback((text: string) => {
    setPrompt(text);
  }, []);

  const handleRun = useCallback(async () => {
    if (!prompt.trim()) {
      toast({ title: "Enter a research prompt", description: "Please describe your research goal above.", variant: "destructive" });
      return;
    }

    setStage("parsing");
    setError(null);
    setParsedPrompt(null);

    try {
      // Step 1: Parse the prompt
      const parsed = await agentsApi.parsePrompt({
        prompt: prompt.trim(),
        generate_pipeline: true,
      });

      setParsedPrompt(parsed.parsed);
      setStage("generating_graph");

      // Step 2: Create a new pipeline
      const pipeline = await pipelinesApi.create({
        name: `Pipeline: ${prompt.slice(0, 60)}${prompt.length > 60 ? "…" : ""}`,
        description: `Auto-generated from Natural Language Studio\nDomain: ${parsed.parsed.domain || "general"}\nIntents: ${(parsed.parsed.intent || []).join(", ")}`,
        graph_definition: (parsed.pipeline_graph || { nodes: [], edges: [] }) as never,
      });

      setPipelineId(pipeline.item.id);
      setStage("creating_pipeline");

      // Step 3: Start the pipeline run
      const run = await pipelinesApi.createRun(pipeline.item.id, {
        prompt: prompt.trim(),
      });

      toast({
        title: "Pipeline running!",
        description: `Your research pipeline has been queued. Run ID: ${run.item.id}`,
      });

      setStage("running");
      router.push(`/pipelines/${pipeline.item.id}/runs/${run.item.id}`);
    } catch (e) {
      const message = e instanceof Error ? e.message : String(e);
      setError(message);
      setStage("error");
      toast({
        title: "Pipeline creation failed",
        description: message,
        variant: "destructive",
      });
    }
  }, [prompt, toast, router]);

  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <header className="border-b border-border/50 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <Brain className="h-6 w-6 text-primary" />
            <span className="font-semibold">Natural Language Studio</span>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/builder" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Open Builder
            </Link>
            <Link href="/pipelines" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Pipelines
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero input section */}
        <section className="relative overflow-hidden py-20 sm:py-28">
          <div className="absolute inset-0 -z-10">
            <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-transparent to-transparent" />
          </div>

          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <div className="text-center">
              <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/5 px-3 py-1 text-sm text-primary">
                <Sparkles className="h-3.5 w-3.5" />
                <span>AI-Powered Research Pipeline Generation</span>
              </div>
              <h1 className="mb-4 text-3xl font-bold tracking-tight sm:text-4xl">
                Describe your research.
                <br />
                <span className="bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                  We build the pipeline.
                </span>
              </h1>
              <p className="mb-10 text-muted-foreground">
                From a single natural-language prompt, Nexus generates a complete
                research pipeline — code, simulations, analysis, and an arXiv-ready paper.
              </p>
            </div>

            {/* Prompt input */}
            <div className="relative">
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="e.g., Develop and rigorously validate an equivariant transformer for ab-initio quantum molecular dynamics of water at 300K…"
                rows={5}
                className={cn(
                  "w-full resize-none rounded-xl border-2 bg-card px-5 py-4 text-base shadow-xl",
                  "placeholder:text-muted-foreground/60",
                  "focus:outline-none focus:ring-0",
                  "transition-all",
                  stage === "idle" && "border-border hover:border-primary/40",
                  (stage === "parsing" || stage === "generating_graph" || stage === "creating_pipeline") && "border-primary/50",
                )}
                disabled={stage !== "idle" && stage !== "error"}
              />

              {/* Character count + run button */}
              <div className="mt-3 flex items-center justify-between">
                <span className="text-xs text-muted-foreground">
                  {prompt.length} / 5000 characters
                </span>
                <div className="flex items-center gap-2">
                  {stage !== "idle" && stage !== "error" && (
                    <span className="flex items-center gap-1.5 text-sm text-muted-foreground">
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      {stage === "parsing" && "Parsing research intent…"}
                      {stage === "generating_graph" && "Generating pipeline graph…"}
                      {stage === "creating_pipeline" && "Creating pipeline…"}
                      {stage === "running" && "Starting run…"}
                    </span>
                  )}
                  <Button
                    size="lg"
                    onClick={handleRun}
                    disabled={!prompt.trim() || (stage !== "idle" && stage !== "error")}
                    loading={stage !== "idle" && stage !== "error" && stage !== "done"}
                    className="shadow-lg shadow-primary/20"
                  >
                    <Zap className="h-4 w-4" />
                    Run Research Pipeline
                  </Button>
                </div>
              </div>
            </div>

            {/* Error state */}
            {stage === "error" && error && (
              <div className="mt-4 rounded-lg border border-destructive/50 bg-destructive/5 p-4">
                <div className="flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-destructive shrink-0 mt-0.5" />
                  <div>
                    <p className="font-medium text-destructive">Pipeline creation failed</p>
                    <p className="mt-1 text-sm text-muted-foreground">{error}</p>
                  </div>
                </div>
                <Button
                  variant="outline"
                  size="sm"
                  className="mt-3"
                  onClick={() => setStage("idle")}
                >
                  Try again
                </Button>
              </div>
            )}

            {/* Parsed prompt preview */}
            {parsedPrompt && stage !== "error" && (
              <div className="mt-6 rounded-xl border border-border bg-card p-5">
                <div className="mb-4 flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                  <span className="text-sm font-medium">Parsed Research Intent</span>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <label className="text-xs font-medium text-muted-foreground">Domain</label>
                    <p className="mt-1 text-sm font-medium capitalize">{parsedPrompt.domain || "General"}</p>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-muted-foreground">Intents</label>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {(parsedPrompt.intent || []).map((i) => (
                        <span key={i} className="rounded-md border border-border bg-muted px-2 py-0.5 text-xs">
                          {i}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {parsedPrompt.suggested_nodes && parsedPrompt.suggested_nodes.length > 0 && (
                  <div className="mt-4">
                    <label className="text-xs font-medium text-muted-foreground">
                      Suggested Pipeline
                    </label>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {parsedPrompt.suggested_nodes.map((nodeType) => (
                        <div
                          key={nodeType}
                          className="flex items-center gap-1.5 rounded-lg border border-border bg-muted/50 px-3 py-1.5"
                        >
                          {AGENT_ICONS[nodeType]}
                          <span className="text-xs font-medium">{AGENT_LABELS[nodeType] || nodeType}</span>
                          <ChevronRight className="h-3 w-3 text-muted-foreground" />
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </section>

        {/* Example prompts */}
        <section className="border-t border-border/50 py-16">
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <h2 className="mb-6 text-xl font-semibold">Try these examples</h2>
            <div className="grid gap-4 sm:grid-cols-3">
              {EXAMPLE_PROMPTS.map((example) => (
                <button
                  key={example.title}
                  onClick={() => handleExampleClick(example.text)}
                  className="group rounded-xl border border-border bg-card p-5 text-left transition-all hover:border-primary/30 hover:shadow-md"
                >
                  <div className="mb-2 flex items-center justify-between">
                    <h3 className="font-medium text-sm group-hover:text-primary transition-colors">
                      {example.title}
                    </h3>
                    <ArrowRight className="h-3.5 w-3.5 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:text-primary" />
                  </div>
                  <p className="text-xs text-muted-foreground leading-relaxed line-clamp-3">
                    {example.text}
                  </p>
                </button>
              ))}
            </div>
          </div>
        </section>

        {/* What happens section */}
        <section className="border-t border-border/50 py-16">
          <div className="mx-auto max-w-4xl px-4 sm:px-6">
            <h2 className="mb-8 text-center text-xl font-semibold">How it works</h2>
            <div className="grid gap-6 sm:grid-cols-5">
              {[
                { step: "1", icon: Brain, title: "Parse Intent", desc: "LLM extracts domain, entities, and required agents" },
                { step: "2", icon: Code2, title: "Generate Code", desc: "Hypothesis → CodeGen → Simulator agents run" },
                { step: "3", icon: FlaskConical, title: "Execute", desc: "Simulations run in isolated Docker sandbox" },
                { step: "4", icon: Microscope, title: "Analyze", desc: "Statistics, UQ, ablation studies" },
                { step: "5", icon: FileText, title: "Publish", desc: "LaTeX paper + CITATION.cff + DOI" },
              ].map((item) => (
                <div key={item.step} className="text-center">
                  <div className="mx-auto mb-3 flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                    <item.icon className="h-5 w-5 text-primary" />
                  </div>
                  <div className="mb-1 text-xs font-medium text-primary">{item.step}</div>
                  <h3 className="text-sm font-semibold">{item.title}</h3>
                  <p className="mt-1 text-xs text-muted-foreground">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
