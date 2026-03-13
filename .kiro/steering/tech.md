# Momentum — Tech Stack

## Frontend
- **Framework**: Next.js 16 (App Router)
- **UI Library**: shadcn/ui (Radix UI primitives)
- **Styling**: Tailwind CSS v4 with custom CSS variables
- **Language**: TypeScript 5 (strict mode)
- **Icons**: lucide-react
- **Notifications**: Sonner (use instead of deprecated shadcn toast)
- **Font**: Inter via next/font/google

## Backend (AWS Free Tier ONLY)
- **Compute**: AWS Lambda (Python 3.12) — 128–256 MB, max 30s timeout
- **AI**: Strands Agents SDK via Amazon Bedrock
  - Claude 3 Haiku: reasoning-heavy agents (Decoder, Diplomat)
  - Amazon Nova Micro: speed-critical agents (Architect)
- **Database**: DynamoDB single-table (`momentum-main`), on-demand billing, TTL enabled
- **API**: Amazon API Gateway (REST), API Key auth, HMAC webhook verification
- **Events**: Amazon EventBridge default bus
- **Infra as Code**: AWS CDK (Python)
- **Secrets**: AWS SSM Parameter Store (SecureString)

## Design System
- Dark glassmorphism aesthetic
- Primary accent: purple `hsl(253 91% 70%)`
- Teal secondary: `hsl(180 80% 50%)` (GENTLE tone, background)
- Amber alert: `hsl(38 95% 60%)` (at-risk tasks, urgent deadlines)
- All card surfaces use `.glass` (backdrop-filter: blur)

## Constraints
- $0 infrastructure cost — AWS Free Tier strictly enforced
- No provisioned DynamoDB capacity — on-demand only
- No paid third-party services
