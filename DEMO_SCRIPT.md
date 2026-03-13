# 🎬 Momentum Hackathon Demo Script

**Duration**: 2-3 minutes  
**Objective**: Demonstrate "Neuro-Adaptive Middleware" value proposition

---

## Setup (Before Judges Arrive)

1. Open dashboard: `http://localhost:3000` or deployed URL
2. Navigate to **Profile** section
3. Enable **ADHD Cognitive Shield** toggle
4. Return to **Inbox** section
5. Ensure demo button is visible and pulsing

---

## Demo Script

### Opening (15 seconds)

> "Momentum is neuro-adaptive middleware for ADHD professionals. It sits between chaotic workplace communication and your calendar, using three AI agents to decode, architect, and diplomatically shield you from cognitive overload."

**Action**: Gesture to the dashboard showing the 3 sections (Inbox, Tasks, Calendar)

---

### The Problem (15 seconds)

> "Imagine you're in deep work when this arrives..."

**Action**: Click **⚡ SIMULATE INBOUND CRISIS** button

**What Judges See**:
- Crisis card appears: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW..."
- Red "SENDER: Aggressive Manager" badge
- PENDING status

> "This is a classic ADHD trigger: aggressive tone, vague deadline, interrupts flow state."

---

### The Solution (30 seconds)

**What Judges See** (automatically):
1. **Processing overlay appears** (1.5s delay)
   - "[DECODER: Neutralizing hostility...]"
   - "[ARCHITECT: Calculating cognitive load...]"
   - "[DIPLOMAT: Scripting professional boundary...]"

> "Watch as three agents work in sequence. The Decoder strips emotional triggers. The Architect calculates cognitive load and finds calendar space. The Diplomat scripts a professional boundary."

2. **Result appears** (4s total)
   - Card transforms to SHIELDED 🔒
   - Decoded task: "Deliver Q3 Review by end of day — 60-minute deep work block scheduled"
   - Toast: "🛡️ Crisis neutralized!"

---

### The Impact (30 seconds)

**Action**: Click **Calendar** tab

**What Judges See**:
- Purple "🛡️ Deep Work" block at Friday 14:00
- "Q3 Review (Protected)" label
- Pulsing animation

> "The hostile message is now a protected 60-minute block on your calendar. No context switching. No emotional hijacking. Just structured, protected time."

**Action**: Click **Profile** tab

> "Notice the ADHD Cognitive Shield is active. This adds buffer blocks before deadlines and intercepts 'ASAP' triggers automatically."

**What Judges See**:
- Dimmed sidebar (focus shielding)
- Breathing aura animation on main content
- ADHD toggle enabled

---

### The Technology (30 seconds)

> "Under the hood, we're using:
> - **Amazon Bedrock** with Nova Micro for agent inference
> - **AWS Lambda** for serverless orchestration
> - **DynamoDB** for single-table design
> - **Slack Events API** for real-time message capture
> - **React** with Tailwind for the dashboard"

**Action**: Hover over "3 Agents Active" indicator in top-right

> "All three agents run in parallel, processing messages in under 3 seconds. Everything stays within AWS Free Tier limits."

---

### The Vision (15 seconds)

> "Momentum isn't just a task manager. It's cognitive middleware that adapts to your neurodivergent brain, protecting your focus and translating chaos into structured, achievable work."

**Action**: Let demo auto-reset (5 seconds after result)

> "Ready for questions?"

---

## Key Talking Points

### For Technical Judges
- Serverless architecture (Lambda + DynamoDB)
- Single-table design pattern
- Event-driven with EventBridge
- Bedrock agent orchestration
- Free Tier optimization

### For Product Judges
- ADHD-specific features (tone analysis, buffer blocks)
- Proactive vs reactive task management
- Cognitive load calculation
- Professional boundary scripting

### For Business Judges
- $0 infrastructure cost (Free Tier)
- Scalable to enterprise (pay-per-request)
- Slack integration (existing workflow)
- Calendar sync (Google/Outlook ready)

---

## Backup Demo (If Live Demo Fails)

1. Show pre-recorded video/GIF of demo flow
2. Walk through static screenshots in `NARRATIVE_DEMO_MODE.md`
3. Show CloudWatch logs of agent processing
4. Demonstrate DynamoDB items being created

---

## Q&A Preparation

### Expected Questions

**Q: How do you handle false positives (non-urgent messages flagged as urgent)?**  
A: The Diplomat agent always drafts a response for review. Users approve before sending. Over time, we can train on user feedback.

**Q: What about privacy? Are messages stored?**  
A: Messages are stored in DynamoDB with TTL (7 days). Users can configure retention. We never train models on user data.

**Q: How does this scale beyond Slack?**  
A: The webhook handler is platform-agnostic. We can add Microsoft Teams, email, or any event source. The agent orchestration is decoupled.

**Q: What's the cost at scale?**  
A: Within Free Tier: $0. At 1000 users with 50 messages/day: ~$150/month (Lambda + DynamoDB + Bedrock). Enterprise pricing available.

**Q: How do you measure success?**  
A: Key metrics: Time to task completion, context switches per day, user-reported stress levels, calendar utilization rate.

---

## Demo Checklist

- [ ] Dashboard loaded and responsive
- [ ] Demo button visible and pulsing
- [ ] ADHD mode enabled in Profile
- [ ] Internet connection stable (for API calls)
- [ ] Browser zoom at 100%
- [ ] No browser console errors
- [ ] Toast notifications enabled
- [ ] Backup slides ready

---

## Timing Breakdown

| Section | Duration | Cumulative |
|---------|----------|------------|
| Opening | 15s | 0:15 |
| Problem | 15s | 0:30 |
| Solution | 30s | 1:00 |
| Impact | 30s | 1:30 |
| Technology | 30s | 2:00 |
| Vision | 15s | 2:15 |
| Q&A | 45s | 3:00 |

---

**Total Demo Time**: 2-3 minutes  
**Wow Factor**: ⚡ Real-time agent orchestration with visual feedback  
**Memorability**: 🛡️ "Cognitive middleware" + "Crisis neutralized"

---

🚀 **Good luck at the hackathon!**
