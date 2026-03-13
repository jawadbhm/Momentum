# App vs Article — Alignment Audit

## ✅ What IS Built (Verified in Code)

| Claim | Where Built | Status |
|-------|-------------|--------|
| "Cognitive Middleware layer" | `page.tsx` — polls live AWS API | ✅ Built |
| "Intercepts messages from Slack" | `DEMO_MODE.md` — Webhook → EventBridge pipeline | ✅ Built |
| **Decoder Agent** (extracts action/context/deadline) | API returns decoded `tasks` with `action`, `context`, `hard_deadline` | ✅ Built |
| **Diplomat Agent** (creates draft responses) | API returns `drafts` with `tone_mode: FIRM/GENTLE/BALANCED` | ✅ Built |
| **Architect Agent** (creates tasks from clear messages) | API returns `tasks` from Architect | ✅ Built |
| Tone Badges (FIRM/GENTLE/BALANCED) | `draft-card.tsx` — colour-coded badges | ✅ Built |
| Approve & Send UI | `draft-card.tsx` — Approve/Reject buttons (TODO endpoint) | ⚠️ UI built, API call stubbed |
| Cognitive Profile (Focus Mode, Auto-Send) | `profile-toggle.tsx` — toggles wired to `PUT /profile` | ✅ Built |
| Ambiguity detection flag | `task-card.tsx` — `ambiguity_flag` shown as "Needs Clarification" | ✅ Built |
| Real-time polling | `page.tsx` — `setInterval(fetchData, 10000)` | ✅ Built |
| Task deadline display & overdue detection | `task-card.tsx` — overdue badge logic | ✅ Built |

---

## ⚠️ Partially Built (Functionality Exists But Incomplete)

| Claim | Gap |
|-------|-----|
| **"Approve & Send"** button | Approve button has `toast.success` only — no actual `POST /drafts/{id}/approve` call. Judges clicking this see a fake success. |
| **Tone Preference** setting | Article & video show a tone slider; profile only has `tone_preference` field stored via API, but there is **no UI slider** in `profile-toggle.tsx` |
| **ADHD Mode Toggle** | Mentioned in article ("ADHD MODE: ON"), referenced in specs, but **not in UI** — only Focus Mode + Auto-Send toggles exist |

---

## ❌ What the Article Claims But Is NOT Built

| Article Claim | Status |
|---------------|--------|
| *"Conversation Memory in DynamoDB — never asks for clarification twice"* | No UI surfacing this. Backend may exist but unverifiable without API test. |
| **Calendar sync** ("15-minute deep-work blocks sync to calendar") | No calendar endpoint, no calendar UI, no calendar component at all |
| **Before/After decoded inbox** (shown in video) | Dashboard shows decoded tasks directly but NO before/after view of the raw message |
| **Neuro-Profile / Cognitive Profile page** | `ProfileToggle` is a tiny card in a settings section — NOT a dedicated profile page |
| **Auto-Send wired to real Slack send** | `auto_send` is stored but there's no code that uses it to actually send messages |

---

## 🏗️ Priority Build List

These are the things I should build to align the app with the article, ranked by impact:

### HIGH PRIORITY (shown in article/video)
1. **ADHD Mode toggle** — Add a toggle to `ProfileToggle` (maps to a `adhd_mode` field on the profile)
2. **Tone slider** — Add a gradient `input type="range"` to `ProfileToggle` for Firm↔Gentle
3. **Approve Draft API** — Wire the "Approve & Send" button to `POST /drafts/{id}/approve`
4. **Raw message display** — Show the original Slack message on `DraftCard` as "trigger" so the before/after is clear

### MEDIUM PRIORITY (good to have for credibility)
5. **Dedicated Cognitive Profile page** — Move `ProfileToggle` to its own `/profile` route with fuller UI
6. **Visual sidebar navigation** — The article mentions Dashboard, but the app has no sidebar/nav

### LOW PRIORITY (backend already handles it)
7. **Calendar section** — A placeholder calendar view showing "work blocks" would complete the story
