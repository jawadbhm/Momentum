# Momentum Dashboard Screenshots

This directory contains high-fidelity screenshots of the Momentum application demonstrating key features and user interactions.

## Screenshot Descriptions

### 1. dashboard-adhd-mode.png
**Main Dashboard with ADHD Focus Shielding Active**
- Dark glassmorphism design with purple accent colors
- Dimming overlay with subtle breathing animation
- Sidebar navigation: Inbox, Drafts, Tasks, Calendar, Profile
- "ADHD Cognitive Shield" toggle in ON position
- Clean, structured layout optimized for neurodivergent users

### 2. crisis-processing-demo.png
**Real-Time Agent Processing Simulation**
- "⚡ SIMULATE INBOUND CRISIS" button prominently displayed
- Hostile message: "WHERE IS THE REPORT?? URGENT!!!" with red "Aggressive Manager" badge
- Processing overlay showing: "AGENTS PROCESSING: Decoder → Diplomat → Architect"
- Loading spinner with purple accent
- Toast notification: "Crisis message intercepted - agents processing..."

### 3. decoded-inbox.png
**Message Transformation - Before/After**
- **Before**: Raw hostile message with aggressive tone indicators
- **After**: Structured task card with:
  - 🔒 SHIELDED badge (cognitive protection active)
  - Clear action: "Deliver quarterly report"
  - Context: "Manager needs Q4 financial summary"
  - Deadline: "Today, 5:00 PM" (resolved from "EOD")
  - Tone analysis: "Aggressive (0.8)" → "Neutralized"

### 4. calendar-blocks.png
**Cognitive Load Aware Work Blocks**
- Calendar view showing automatically generated 15-minute blocks
- "Report Writing - Block 1/3" (45 minutes total, decomposed)
- Buffer block: "Prep Time" (5 minutes before deadline)
- Color coding: Purple for focus work, teal for breaks
- Cognitive load indicator: "Medium" with visual gauge

### 5. diplomat-draft.png
**Tone Analysis & Professional Response Draft**
- Original message analysis:
  - Tone Score: 0.8 (Aggressive)
  - Ambiguous elements: ["deadline unclear", "scope undefined"]
- Draft response (FIRM mode):
  - "I understand this is urgent. To ensure I deliver exactly what you need..."
  - Two interpretation options provided
  - Conversation memory check: "No previous clarifications in this thread"
- Approval buttons: "Send Draft" / "Edit" / "Decline"

## Technical Implementation Notes

### Design System
- **Colors**: 
  - Background: `#0a0a0a` (deep black)
  - Primary: `#8b5cf6` (purple)
  - Success: `#10b981` (green)
  - Danger: `#ef4444` (red)
  - Warning: `#f59e0b` (amber)

### Glassmorphism Effects
- `backdrop-filter: blur(12px)`
- `background: rgba(255,255,255,0.06)`
- `border: 1px solid rgba(255,255,255,0.1)`
- Subtle drop shadows and glows

### ADHD-Specific Features
- Focus shielding: 40% opacity overlay with breathing animation
- High contrast text for readability
- Minimal cognitive load with clear visual hierarchy
- Consistent spacing and predictable layouts

### Responsive Design
- Mobile-first approach
- Touch-friendly button sizes (44px minimum)
- Readable font sizes (16px minimum)
- Accessible color contrast ratios (WCAG AA compliant)

## Screenshot Capture Settings

- **Resolution**: 1920x1080 (16:9)
- **Browser**: Chrome with device emulation
- **Zoom Level**: 100%
- **Color Profile**: sRGB
- **Format**: PNG with transparency support

## Usage in Article

These screenshots are referenced in the submission article to demonstrate:
1. **Visual Design**: Professional, accessible interface
2. **Core Functionality**: Agent processing and message transformation
3. **ADHD Features**: Focus shielding and cognitive protection
4. **User Experience**: Smooth interactions and clear feedback
5. **Technical Innovation**: Real-time AI agent orchestration

Each screenshot includes callouts and annotations to highlight key features and explain the cognitive accessibility benefits for neurodivergent users.