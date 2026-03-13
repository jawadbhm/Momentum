# AIdeas: Momentum — A Nervous System Buffer

> **Publish deadline**: March 13, 2026, 8:00 PM UTC
> **Platform**: AWS Builder Center
> **Tags**: `#aideas-2026` · `#neurodiversity` · `#accessibility` · `#mental-health`
> **Cover image**: 
> ![Momentum Cover Image](file:///C:/Users/dell/.gemini/antigravity/brain/0a06faa5-881f-4d30-a31f-ac29fd27bc4e/momentum_cover_image_1773308808400.png)

---

## 1. App category
**Workplace Efficiency & Cognitive Accessibility**

---

## 2. My vision: A Nervous System Buffer
Momentum is the world’s first **neuro-adaptive interface** for the enterprise.

I built this project because, as someone living with ADHD and anxiety, workplace communication can be visceral. A single "URGENT!!" Slack notification at 4:55 PM isn't just a ping; it's a cortisol spike. It's a physical state of fight-or-flight that can derail my entire day.

We often talk about physical accessibility, but we rarely address **Cognitive Accessibility**. For the 20% of the workforce with ADHD, Autism, or Dyslexia, vague or aggressive communication causes executive dysfunction and profound burnout.

My vision was to build an invisible **"Cognitive Middleware"** layer. It lives between your communication channels and your mind. It doesn't just summarize; it translates. Momentum uses a swarm of **Strands Agents** to intercept messages, strip away passive-aggressive tones, and reformat instructions into the specific structures (e.g., clear checklists, 15-minute deep-work blocks) that my brain processes best.

---

## 3. Why this matters: Preserving Social Capital
This matters because neurodiversity is a talent advantage, but current tools treat it like a bug.

A brilliant engineer with ADHD might miss a deadline not because they can't code, but because the instructions were buried in a wall of ambiguous text. Momentum solves this at the protocol layer. By using the **Diplomat Agent** to autonomously negotiate ambiguity (e.g., asking "Does this need to be done by Thursday?" so the user doesn't have to), we preserve the user's social capital and reduce anxiety. It turns the exhausting work of "masking" into background automation, allowing neurodivergent talent to focus on deep work.

---

## 4. How I built this
I architected Momentum as an **Event-Driven Serverless** application on AWS to ensure it was fast, invisible, and 100% within the Free Tier.

- **Orchestration**: Strands Agents SDK managing Decoder, Architect, and Diplomat agents.
- **AI Engine**: Amazon Bedrock (Claude 3 Haiku for nuance, Nova Micro for speed).
- **Milestone**: The hardest logic was the **Conversation Memory** in DynamoDB. To prevent the agent from being annoying, I built a system that ensures it never asks for a deadline or clarification twice.

---

## 5. Demo
(Video embedded below)

![Cinematic Demo Video](file:///C:/Users/dell/.gemini/antigravity/brain/0a06faa5-881f-4d30-a31f-ac29fd27bc4e/video_final.mp4)

---

## 6. What I learned
The best AI isn't a chatbot you talk to; it's a system that works for you in the background. Building with **AWS Free Tier** constraints forced me to design a more disciplined, faster application that prioritizes cognitive calm over complex UI.

---

*Built for the 10,000 AIdeas Competition. Powered by AWS.*
