# @rcn/frontend

Next.js 15 frontend application for ResearchCode Nexus.

## Features

- Next.js 15 App Router with React 19 and Partial Prerendering
- Visual pipeline builder with React Flow 12
- Natural Language Studio for research prompts
- Real-time collaboration (Yjs)
- PWA with offline support
- Dark-mode-first UI with shadcn/ui

## Development

```bash
npm run dev
```

## Architecture

```
src/
├── app/              # Next.js App Router pages
├── components/        # React components
│   ├── builder/       # Visual pipeline builder
│   ├── studio/        # Natural language studio
│   ├── ui/           # shadcn/ui components
│   └── shared/       # Cross-app shared components
├── lib/              # Utilities and helpers
├── hooks/            # Custom React hooks
├── stores/           # Zustand + Jotai state
├── types/            # TypeScript type definitions
└── styles/           # Global styles and Tailwind
```
