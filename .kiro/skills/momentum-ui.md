---
name: Momentum UI Component
description: Protocol for creating or updating Next.js frontend components in the Momentum dashboard.
author: Momentum Team
version: 1.0.0
---

# Writing Momentum UI Components

When instructed to build or modify the frontend dashboard, adhere to the following strict conventions to ensure architectural consistency and adherence to the design system.

## 1. Component Location & Imports
- All feature-specific components belong in `src/components/` (e.g., `src/components/draft-card.tsx`).
- Do NOT modify the low-level primitives in `src/components/ui/`.
- Use the `@/` alias for all absolute imports (e.g., `import { Card } from "@/components/ui/card"`).

## 2. Styling & Design System
- Momentum uses a **Dark Glassmorphism** aesthetic. The root `html` element already has the `dark` class applied.
- **Do not invent arbitrary Tailwind hex values.** Stick to the configured theme variables.
- Use the following specific aesthetic rules for surfaces:
  - For cards/panels: Apply the utility class `glass` (defined in CSS for backdrop blur) alongside `bg-background/60`.
  - For primary accents (Purple): Use `text-primary` or `bg-primary`.
  - For warning/urgent states (Amber): Use `text-amber-500` or `bg-amber-500/10`.
  - For subtle/gentle states (Teal): Use `text-teal-400` or `bg-teal-400/10`.
- Merge dynamic classes safely using the custom `cn()` utility from `@/lib/utils`.

## 3. State & React Server Components (RSC)
- Under Next.js App Router conventions, default to Server Components unless the component requires interactivity.
- If interactivity (e.g., `useState`, `onClick`) is required, you MUST include the `"use client";` directive at the absolute top of the file.
- Separate data fetching (Server) from interactive UI (Client) whenever possible.

## 4. Notifications
- Use the `sonner` toaster for user feedback.
- Import `toast` from `sonner`. DO NOT use the deprecated shadcn `useToast` hook.
- Example: `toast.success("Draft approved and sent")` or `toast.error("Failed to connect")`.

## Example Scaffold

```tsx
"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

interface DraftCardProps {
  id: string;
  tone: "FIRM" | "GENTLE" | "BALANCED";
  content: string;
}

export function DraftCard({ id, tone, content }: DraftCardProps) {
  const handleApprove = async () => {
    // Implementation
    toast.success("Draft sent to Slack");
  };

  return (
    <Card className={cn("glass border-primary/20 bg-background/60")}>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Draft Response</CardTitle>
        <Badge variant="outline" className={cn(
          tone === "FIRM" ? "text-primary border-primary" : "text-teal-400 border-teal-400"
        )}>
          {tone}
        </Badge>
      </CardHeader>
      <CardContent>
        <p className="text-sm text-foreground/80">{content}</p>
        {/* Action buttons... */}
      </CardContent>
    </Card>
  );
}
```
