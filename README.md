# Momentum — A Nervous System Buffer

![Momentum Cover Image](momentum-demo/screenshots/momentum-cover.png)

> **Neuro-adaptive AI middleware that transforms hostile workplace communication into ADHD-friendly, structured formats using AWS serverless architecture**

## 🧠 Vision

Momentum is the world's first **neuro-adaptive interface** for the enterprise. It acts as an invisible "Cognitive Middleware" layer between noisy workplace communication and the human brain, specifically designed for the 20% of knowledge workers with ADHD, Autism, or Dyslexia.

## 🚀 Live Demo

**[Open the requirements workspace](https://momentum-t55p.vercel.app/workspace)**

Review a sample BRD, RACI, milestone schedule, dependency log, or before-and-after QA trace. Download the BRD as Markdown and the tracker as CSV. The [benchmark scorecard](https://momentum-t55p.vercel.app/workspace?view=evaluation) documents the 30-case suite. The [workspace guide](docs/requirements-workspace.md) covers the Bedrock connection, benchmark, and user pilot.

[Original workplace demo](https://momentum-t55p.vercel.app/dashboard)

## ⚡ Key Features

- **🔍 Decoder Agent**: Parses corporate speak into structured `{Action, Context, Hard_Deadline}`
- **🤝 Diplomat Agent**: Drafts professional responses and negotiates ambiguity autonomously
- **🏗️ Architect Agent**: Decomposes tasks into ≤15-minute ADHD-friendly work blocks
- **📅 Calendar Integration**: Cognitive-load-aware scheduling with automatic buffer time
- **🛡️ Tone Filtering**: Transforms aggressive messages into calm, structured formats

## 🏗️ Architecture

Built entirely on **AWS Free Tier** using:

- **Frontend**: Next.js 15 + Tailwind CSS + shadcn/ui
- **Backend**: AWS Lambda (Python 3.12) + DynamoDB + EventBridge
- **AI**: Amazon Bedrock (Claude 3 Haiku + Nova Micro) via Strands Agents SDK
- **Infrastructure**: AWS CDK for Infrastructure as Code

## 🎯 Original prototype estimates

- **Context Switches**: -40% (fewer interruptions)
- **Task Completion**: +30% (structured time blocks)
- **Stress Levels**: -50% (tone filtering, boundaries)
- **Calendar Utilization**: +60% (automated scheduling)

## 💰 Cost Optimization

- **Demo**: $0/month (AWS Free Tier)
- **Production**: ~$150/month for 1000 users
- Zero provisioned capacity, on-demand billing only

## 🏆 Awards

- **AWS AIdeas 2026 Competition** Submission
- **#neurodiversity** · **#accessibility** · **#mental-health**

## 📖 Documentation

- [AWS Builder Center Article](AIDEAS_SUBMISSION_ARTICLE.md)
- [Architecture Diagram](diagrams/momentum-architecture.md)
- [Project Specifications](.kiro/specs/momentum/)

## 🤝 Contributing

This project follows Spec-Driven Development. All feature work traces back to requirements in `.kiro/specs/momentum/requirements.md`.

---

*Built with ❤️ for neurodivergent knowledge workers. Powered by AWS.*