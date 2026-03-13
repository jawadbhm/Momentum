# Screenshot Capture Guide for Submission

## Prerequisites
1. Start the Momentum dashboard: `cd momentum-ui && npm run dev`
2. Open http://localhost:3000 in Chrome
3. Set browser window to 1920x1080 resolution
4. Use Chrome DevTools to ensure consistent viewport

## Screenshots to Capture

### 1. Dashboard Overview - ADHD Focus Mode
**File**: `screenshots/dashboard-adhd-mode.png`
**Steps**:
1. Navigate to the main dashboard
2. Go to Profile section and enable "ADHD Cognitive Shield"
3. Return to Inbox section
4. Capture full screen showing:
   - Dimming overlay with breathing animation
   - Sidebar navigation (Inbox, Drafts, Tasks, Calendar, Profile)
   - Glassmorphism cards with purple accents
   - Clean, structured layout

### 2. Crisis Message Processing Demo
**File**: `screenshots/crisis-processing-demo.png`
**Steps**:
1. Navigate to Inbox section
2. Click "⚡ SIMULATE INBOUND CRISIS" button
3. Capture during processing phase showing:
   - Hostile message: "WHERE IS THE REPORT?? URGENT!!!"
   - Red "Aggressive Manager" badge
   - Processing overlay: "AGENTS PROCESSING: Decoder → Diplomat → Architect"
   - Loading spinner with purple accent

### 3. Decoded Inbox - Message Transformation
**File**: `screenshots/decoded-inbox.png`
**Steps**:
1. After demo completes, capture the transformed message card
2. Show the before/after transformation:
   - 🔒 SHIELDED badge
   - Structured task format
   - Clear action, context, deadline
   - Tone neutralization indicator

### 4. Calendar Integration
**File**: `screenshots/calendar-blocks.png`
**Steps**:
1. Navigate to Calendar section
2. Capture showing:
   - Automatically generated 15-minute work blocks
   - Buffer blocks before deadlines
   - Color coding (purple for focus, teal for breaks)
   - Cognitive load indicators

### 5. Diplomat Draft Response
**File**: `screenshots/diplomat-draft.png`
**Steps**:
1. Navigate to Drafts section
2. Capture showing:
   - Draft response with tone analysis
   - "Aggressive (0.8)" → "FIRM mode" indicator
   - Professional response text
   - Approval buttons: "Send Draft" / "Edit" / "Decline"

## Technical Settings

### Browser Setup
- **Browser**: Chrome (latest version)
- **Window Size**: 1920x1080
- **Zoom**: 100%
- **DevTools**: F12 → Toggle device toolbar → Responsive → 1920x1080

### Screenshot Quality
- **Format**: PNG (for transparency support)
- **Quality**: High resolution, no compression
- **Color Profile**: sRGB
- **File Size**: Optimize for web (< 2MB per image)

### Capture Tools
- **Windows**: Snipping Tool or Win + Shift + S
- **Mac**: Cmd + Shift + 4
- **Chrome Extension**: Full Page Screen Capture (for scrolling content)

## Post-Processing

### Image Editing (Optional)
1. **Crop**: Remove browser chrome, focus on application
2. **Annotations**: Add callouts for key features
3. **Compression**: Optimize file size while maintaining quality
4. **Naming**: Use exact filenames specified above

### Quality Checklist
- [ ] High resolution (1920x1080 or equivalent)
- [ ] Clear text (readable at 100% zoom)
- [ ] Proper color representation
- [ ] No browser UI elements
- [ ] Consistent styling across screenshots
- [ ] File size < 2MB each

## Integration with Article

Once screenshots are captured:
1. Place files in `screenshots/` directory
2. Update article to use actual image references:
   ```markdown
   ![Dashboard Overview](screenshots/dashboard-adhd-mode.png)
   ```
3. Add descriptive captions explaining key features
4. Ensure all referenced files exist before submission

## Backup Plan

If live screenshots aren't available:
1. Use the detailed descriptions in `screenshots/README.md`
2. Create mockups using design tools (Figma, Sketch)
3. Generate wireframes showing key UI elements
4. Include architecture diagram as primary visual

## Final Verification

Before submission:
- [ ] All 5 screenshots captured and saved
- [ ] Files are properly named and located
- [ ] Images display correctly in markdown preview
- [ ] File sizes are optimized for web
- [ ] Quality meets professional standards