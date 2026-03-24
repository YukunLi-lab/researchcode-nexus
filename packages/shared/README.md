# @rcn/shared

Shared TypeScript types, Zod schemas, and utilities for ResearchCode Nexus.

## What's Here

- **Types** — Shared TypeScript interfaces across frontend and backend
- **Schemas** — Zod schemas for runtime validation
- **Utils** — Shared utility functions (cn, formatDate, etc.)

## Build

```bash
npm run build
```

## Published Schemas

| Schema | Purpose |
|--------|---------|
| `PipelineSchema` | Research pipeline configuration |
| `AgentNodeSchema` | Visual builder node definition |
| `ResearchPromptSchema` | Natural language prompt parsing |
| `ArtifactSchema` | Versioned data/model artifacts |
| `ProvenanceSchema` | W3C PROV-O provenance graph |
