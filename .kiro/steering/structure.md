# Momentum — Project Structure

## Repository Layout
```
momentum/
├── momentum-ui/              ← Next.js + shadcn/ui frontend (THIS project)
│   ├── .kiro/
│   │   ├── steering/         ← Project configuration
│   │   │   ├── product.md
│   │   │   ├── tech.md
│   │   │   └── structure.md
│   │   └── specs/
│   │       └── momentum/     ← SDD specification files
│   │           ├── requirements.md
│   │           ├── design.md
│   │           └── tasks.md
│   ├── src/
│   │   ├── app/              ← Next.js App Router pages
│   │   ├── components/       ← React components (build here)
│   │   │   └── ui/           ← shadcn/ui primitives (DO NOT EDIT)
│   │   └── lib/              ← Utilities and types
│   └── package.json
│
├── agents/                   ← Python Strands agent classes
│   ├── base.py
│   ├── decoder.py
│   ├── diplomat.py
│   ├── architect.py
│   └── orchestrator.py
├── lambda/                   ← Lambda handler entry points
│   ├── webhook_handler.py
│   ├── agent_orchestrator.py
│   └── calendar_sync.py
├── infra/                    ← AWS CDK stack
│   └── momentum_stack.py
├── tests/                    ← pytest unit tests
└── docs/                     ← SDD PDFs + markdown originals
```

## Component Conventions
- Custom components go in `src/components/` (e.g., `draft-card.tsx`)
- shadcn/ui primitives live in `src/components/ui/` — never modify these
- Types in `src/lib/types.ts`
- Mock data for dev in `src/lib/mock-data.ts`
- API client calls in `src/lib/api.ts`

## Naming Conventions
- Component files: `kebab-case.tsx`
- Type names: `PascalCase`
- CSS classes: Tailwind utilities + custom `.glass`, `.glow-purple` helpers
