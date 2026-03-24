import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Brain,
  FlaskConical,
  Github,
  LineChart,
  Microscope,
  Play,
  Users,
  Zap,
} from "lucide-react";

const features = [
  {
    icon: Brain,
    title: "Visual Multi-Agent Builder",
    description:
      "Drag-and-drop nodes for hypothesis research, code generation, physics simulation, results analysis, and paper writing via React Flow.",
    color: "text-indigo-400",
    href: "/builder",
  },
  {
    icon: Microscope,
    title: "Natural Language Studio",
    description:
      'Describe your research in plain English — receive a complete GitHub repo with code, data, Docker, LaTeX, and results dashboard.',
    color: "text-teal-400",
    href: "/studio",
  },
  {
    icon: FlaskConical,
    title: "5 Scientific Templates",
    description:
      "Equivariant Neural ODEs, Quantum Circuit Optimization, Molecular Dynamics, Symbolic Regression, and Bayesian Optimization.",
    color: "text-amber-400",
    href: "/pipelines",
  },
  {
    icon: BookOpen,
    title: "FAIR by Design",
    description:
      "Every pipeline produces versioned artifacts, W3C PROV provenance graphs, CITATION.cff, and arXiv-ready LaTeX skeletons.",
    color: "text-emerald-400",
    href: "/pipelines",
  },
];

const recentPipelines = [
  { id: "1", name: "Equivariant Transformer for Water MD", status: "running", updatedAt: "2 min ago" },
  { id: "2", name: "Qubit Routing RL Optimizer", status: "completed", updatedAt: "1 hour ago" },
  { id: "3", name: "Symbolic Regression for Force Fields", status: "draft", updatedAt: "3 hours ago" },
];

export default function HomePage() {
  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary/10">
              <Zap className="h-5 w-5 text-primary" />
            </div>
            <span className="font-semibold text-foreground">ResearchCode Nexus</span>
          </div>
          <nav className="hidden items-center gap-6 md:flex">
            <Link href="/builder" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Builder
            </Link>
            <Link href="/studio" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Studio
            </Link>
            <Link href="/pipelines" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Pipelines
            </Link>
            <Link href="/docs" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Docs
            </Link>
          </nav>
          <div className="flex items-center gap-3">
            <Link
              href="/studio"
              className="hidden items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow-sm transition-colors hover:bg-primary/90 sm:flex"
            >
              <Play className="h-4 w-4" />
              New Pipeline
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero */}
        <section className="relative overflow-hidden py-24 sm:py-32">
          {/* Background gradient */}
          <div className="absolute inset-0 -z-10">
            <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-secondary/5" />
            <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[600px] bg-primary/5 rounded-full blur-3xl" />
          </div>

          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="mx-auto max-w-3xl text-center">
              <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/5 px-3 py-1 text-sm text-primary">
                <Zap className="h-3.5 w-3.5" />
                <span>FAIR-compliant · Reproducible · Open Source</span>
              </div>
              <h1 className="mb-6 text-4xl font-bold tracking-tight sm:text-5xl lg:text-6xl">
                Research pipelines,{" "}
                <span className="bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                  from prompt to publication
                </span>
              </h1>
              <p className="mb-10 text-lg text-muted-foreground sm:text-xl">
                Generate, execute, validate, and publish full-stack scientific research pipelines
                in physics, AI, computational science, and quantum computing — all from a single
                natural-language prompt.
              </p>
              <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
                <Link
                  href="/studio"
                  className="group inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-3 text-base font-semibold text-primary-foreground shadow-lg shadow-primary/25 transition-all hover:bg-primary/90 hover:shadow-xl hover:shadow-primary/20"
                >
                  <Play className="h-4 w-4" />
                  Start Research
                  <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                </Link>
                <Link
                  href="/builder"
                  className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-6 py-3 text-base font-medium text-foreground shadow-sm transition-colors hover:bg-muted"
                >
                  Open Builder
                </Link>
                <Link
                  href="https://github.com/your-org/researchcode-nexus"
                  className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-6 py-3 text-base font-medium text-foreground shadow-sm transition-colors hover:bg-muted"
                >
                  <Github className="h-4 w-4" />
                  GitHub
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* Features */}
        <section className="py-16 sm:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="mx-auto max-w-2xl text-center">
              <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
                Everything a researcher needs
              </h2>
              <p className="mt-3 text-muted-foreground">
                From idea to arXiv-ready paper in minutes, not weeks.
              </p>
            </div>
            <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
              {features.map((feature) => (
                <Link
                  key={feature.title}
                  href={feature.href}
                  className="group relative rounded-xl border border-border bg-card p-6 shadow-sm transition-all hover:border-primary/30 hover:shadow-md hover:shadow-primary/5"
                >
                  <div className={`mb-4 inline-flex rounded-lg p-2.5 ${feature.color} bg-current/10`}>
                    <feature.icon className="h-6 w-6" />
                  </div>
                  <h3 className="mb-2 font-semibold">{feature.title}</h3>
                  <p className="text-sm text-muted-foreground">{feature.description}</p>
                </Link>
              ))}
            </div>
          </div>
        </section>

        {/* Recent Pipelines */}
        <section className="border-t border-border/50 py-16 sm:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-2xl font-bold tracking-tight">Recent Pipelines</h2>
                <p className="mt-1 text-muted-foreground">Your active research pipelines</p>
              </div>
              <Link
                href="/pipelines"
                className="inline-flex items-center gap-1 text-sm text-primary hover:underline"
              >
                View all
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </div>

            <div className="mt-8 grid gap-4 sm:grid-cols-3">
              {recentPipelines.map((pipeline) => (
                <Link
                  key={pipeline.id}
                  href={`/pipelines/${pipeline.id}`}
                  className="group rounded-xl border border-border bg-card p-5 shadow-sm transition-all hover:border-primary/30 hover:shadow-md"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2">
                      {pipeline.status === "running" && (
                        <span className="relative flex h-2 w-2">
                          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
                          <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
                        </span>
                      )}
                      {pipeline.status === "completed" && (
                        <span className="flex h-2 w-2">
                          <span className="h-2 w-2 rounded-full bg-primary" />
                        </span>
                      )}
                      {pipeline.status === "draft" && (
                        <span className="flex h-2 w-2">
                          <span className="h-2 w-2 rounded-full bg-muted-foreground" />
                        </span>
                      )}
                      <span className="text-sm text-muted-foreground capitalize">
                        {pipeline.status}
                      </span>
                    </div>
                    <LineChart className="h-4 w-4 text-muted-foreground transition-transform group-hover:text-primary" />
                  </div>
                  <h3 className="mt-3 font-medium group-hover:text-primary">{pipeline.name}</h3>
                  <p className="mt-1 text-sm text-muted-foreground">Updated {pipeline.updatedAt}</p>
                </Link>
              ))}
            </div>
          </div>
        </section>

        {/* Quick Start CTA */}
        <section className="border-t border-border/50 py-16 sm:py-24">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="relative overflow-hidden rounded-2xl border border-border bg-gradient-to-br from-primary/10 via-card to-secondary/10 p-10 sm:p-16">
              <div className="relative z-10 mx-auto max-w-2xl text-center">
                <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
                  Ready to accelerate your research?
                </h2>
                <p className="mt-4 text-lg text-muted-foreground">
                  Try: &quot;Develop and validate an equivariant transformer for ab-initio molecular
                  dynamics of water at 300K.&quot;
                </p>
                <Link
                  href="/studio"
                  className="mt-8 inline-flex items-center gap-2 rounded-lg bg-primary px-8 py-4 text-base font-semibold text-primary-foreground shadow-lg shadow-primary/25 transition-all hover:bg-primary/90"
                >
                  <Brain className="h-5 w-5" />
                  Launch Natural Language Studio
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-border/50 py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-3">
              <Zap className="h-5 w-5 text-primary" />
              <span className="text-sm text-muted-foreground">
                ResearchCode Nexus · MIT License · 2024
              </span>
            </div>
            <div className="flex items-center gap-6">
              <Link href="/docs" className="text-sm text-muted-foreground hover:text-foreground">
                Documentation
              </Link>
              <Link href="/github" className="text-sm text-muted-foreground hover:text-foreground">
                GitHub
              </Link>
              <Link href="/SECURITY" className="text-sm text-muted-foreground hover:text-foreground">
                Security
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
