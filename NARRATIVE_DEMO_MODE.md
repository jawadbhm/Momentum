# 🏆 Narrative Demo Mode - Implementation Complete

**Status**: ✅ Ready for Hackathon Demo  
**Date**: March 12, 2026

---

## Overview

The "Narrative Demo Mode" transforms the Momentum dashboard into a compelling live demonstration of the "Neuro-Adaptive Middleware" value proposition. With a single button click, judges witness the complete 3-agent orchestration flow in action.

---

## Features Implemented

### 1. ⚡ SIMULATE INBOUND CRISIS Button

**Location**: Top of sidebar, above navigation  
**Styling**: 
- Vibrant gradient: `from-indigo-600 to-purple-600`
- White semi-bold text
- Constant subtle pulse animation (`animate-pulse`)
- Hover effects with lighter gradient
- Disabled state during demo execution

**Behavior**:
- Triggers the complete demo sequence
- Automatically switches to Inbox view
- Disabled during demo to prevent multiple triggers

### 2. Phase-Based Demo Logic

The demo follows a precise 3-phase orchestration:

#### Phase 1: The Input (0s)
- Injects a "High Stress" card into the Inbox
- **Sender**: "Aggressive Manager"
- **Content**: "WHERE IS THE Q3 REVIEW?? I needed it an hour ago!! Stop wasting time and get it to me NOW..."
- **Visual**: Red sender badge at top of card
- **Status**: PENDING badge

#### Phase 2: Agent Processing (1.5s - 4s)
Dynamic processing overlay cycles through:
1. **[DECODER: Neutralizing hostility...]** (800ms)
2. **[ARCHITECT: Calculating cognitive load...]** (800ms)
3. **[DIPLOMAT: Scripting professional boundary...]** (900ms)

**Visual Effects**:
- Blue overlay with backdrop blur (`bg-blue-600/20 backdrop-blur-sm`)
- Pulsing animation
- Processing text in blue-300 with bold uppercase tracking

#### Phase 3: The Result (4s)
- Card transforms to SHIELDED 🔒 badge
- **Decoded Task**: "Deliver Q3 Review by end of day — 60-minute deep work block scheduled"
- **Calendar**: Automatically adds purple "🛡️ Deep Work" block at Friday 14:00
- **Toast Notification**: "🛡️ Crisis neutralized! Task decoded and scheduled."
- **Auto-reset**: Demo clears after 5 seconds

### 3. ADHD "Focus Shielding" Visuals

When `adhd_mode` is enabled in the Profile:

#### Dimming Effect
- Persistent dark overlay: `bg-black/40 backdrop-blur-sm`
- Applied to entire viewport
- Pointer-events disabled (non-interactive)
- Minimizes peripheral noise

#### Focus Aura (Breathing Animation)
- Custom CSS keyframe animation: `focus-breathe`
- 4-second ease-in-out infinite loop
- Subtle scale transform: `1.0` → `1.005` → `1.0`
- Dynamic shadow: `0 0 50px -12px rgba(59,130,246,0.3)` → `0 0 60px -8px rgba(59,130,246,0.5)`
- Applied to main content container

---

## Technical Implementation

### State Management

```typescript
// Demo mode state
const [isDemoRunning, setIsDemoRunning] = useState(false);
const [demoPhase, setDemoPhase] = useState<"input" | "processing" | "result" | null>(null);
const [demoProcessingStep, setDemoProcessingStep] = useState<"decoder" | "architect" | "diplomat" | null>(null);
const [demoInboxItem, setDemoInboxItem] = useState<any>(null);
const [demoCalendarBlock, setDemoCalendarBlock] = useState(false);
```

### Demo Orchestration

The demo uses a `useEffect` hook with async/await timing:
- Precise phase transitions with `setTimeout` promises
- Sequential agent processing steps
- Automatic cleanup and reset
- Toast notifications for user feedback

### Hydration Safety

All demo state checks include `mounted` boolean to prevent SSR mismatches:
```typescript
const [mounted, setMounted] = useState(false);
useEffect(() => { setMounted(true); }, []);
```

### Smooth Transitions

All card transformations use:
```css
transition-all duration-1000 ease-in-out
```

This creates the smooth "Aha!" moment without jarring visual changes.

---

## Component Updates

### Modified Components

1. **Sidebar**
   - Added demo trigger button
   - Props: `onStartDemo`, `isDemoRunning`

2. **InboxCard**
   - Added processing overlay support
   - Props: `sender`, `isProcessing`, `processingStep`
   - Conditional rendering of agent processing text

3. **DecodedInboxSection**
   - Accepts demo item injection
   - Props: `demoItem`, `isProcessing`, `processingStep`
   - Prioritizes demo item at top of list

4. **CalendarSectionSimple**
   - Added demo block rendering
   - Props: `demoBlock`
   - Purple "Protected Block" styling for demo

5. **Main Layout**
   - ADHD focus shielding overlay
   - Focus aura animation on main content
   - Z-index layering for proper stacking

---

## CSS Additions

### globals.css

```css
/* ADHD Focus Shielding - Breathing Aura */
@keyframes focus-breathe {
  0%, 100% {
    transform: scale(1);
    box-shadow: 0 0 50px -12px rgba(59, 130, 246, 0.3);
  }
  50% {
    transform: scale(1.005);
    box-shadow: 0 0 60px -8px rgba(59, 130, 246, 0.5);
  }
}

.focus-aura {
  animation: focus-breathe 4s ease-in-out infinite;
}
```

---

## Demo Flow Timeline

```
T+0.0s  → Phase 1: Input
          - Crisis card appears in Inbox
          - Red "SENDER: Aggressive Manager" badge
          - PENDING status

T+1.5s  → Phase 2: Processing begins
          - Blue overlay appears
          - "[DECODER: Neutralizing hostility...]"

T+2.3s  → Decoder → Architect
          - "[ARCHITECT: Calculating cognitive load...]"

T+3.1s  → Architect → Diplomat
          - "[DIPLOMAT: Scripting professional boundary...]"

T+4.0s  → Phase 3: Result
          - Overlay disappears
          - Card shows SHIELDED 🔒 badge
          - Decoded task text updated
          - Calendar block appears (Friday 14:00)
          - Success toast notification

T+9.0s  → Auto-reset
          - Demo state cleared
          - Button re-enabled
```

---

## Testing Checklist

- [x] Demo button appears in sidebar
- [x] Button has pulse animation when idle
- [x] Button disabled during demo
- [x] Crisis card appears with correct styling
- [x] Processing overlay cycles through all 3 agents
- [x] Card transforms to SHIELDED badge
- [x] Calendar block appears at correct time
- [x] Toast notification displays
- [x] Demo auto-resets after 5 seconds
- [x] ADHD mode dimming works
- [x] Focus aura breathing animation works
- [x] No hydration errors
- [x] Smooth transitions (1000ms ease-in-out)

---

## Judge Impact

### The "Aha!" Moment

1. **Before**: Judges see a static dashboard
2. **Click**: ⚡ SIMULATE INBOUND CRISIS
3. **Watch**: Real-time agent orchestration unfolds
4. **Result**: Hostile message → Professional task + Protected time block

### Key Takeaways

- **Neuro-Adaptive**: System adapts to aggressive tone automatically
- **Middleware**: Sits between raw input and user's calendar
- **ADHD-Friendly**: Visual focus shielding demonstrates cognitive load management
- **Production-Ready**: Smooth, polished, professional execution

---

## Files Modified

1. `momentum-ui/src/app/page.tsx` - Main demo logic and component updates
2. `momentum-ui/src/app/globals.css` - Focus aura animation

---

## Next Steps (Optional Enhancements)

1. Add sound effects for phase transitions
2. Implement multiple demo scenarios (passive tone, clear task)
3. Add "Replay Demo" button after completion
4. Create demo mode toggle for continuous loop
5. Add analytics tracking for demo button clicks

---

**Status**: 🚀 Ready for Hackathon Presentation!

The Narrative Demo Mode is fully functional and provides a compelling, visual demonstration of Momentum's core value proposition as "Neuro-Adaptive Middleware" for ADHD professionals.
