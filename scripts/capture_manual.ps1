# Manual Screenshot Capture Helper
# Run this script and follow the prompts

Write-Host "📸 Momentum Screenshot Capture Helper" -ForegroundColor Cyan
Write-Host "Make sure the dashboard is running at http://localhost:3000" -ForegroundColor Yellow
Write-Host ""

# Create screenshots directory
New-Item -ItemType Directory -Force -Path "screenshots" | Out-Null

# Function to wait for user input
function Wait-ForScreenshot {
    param($description, $filename)
    
    Write-Host "📋 $description" -ForegroundColor Green
    Write-Host "   File: screenshots/$filename" -ForegroundColor Gray
    Write-Host "   Press ENTER when ready to continue..." -ForegroundColor Yellow
    Read-Host
}

Write-Host "🚀 Starting screenshot capture process..." -ForegroundColor Cyan
Write-Host ""

# Screenshot 1
Wait-ForScreenshot "Navigate to dashboard, enable ADHD mode in Profile, return to Inbox" "dashboard-adhd-mode.png"

# Screenshot 2  
Wait-ForScreenshot "Click '⚡ SIMULATE INBOUND CRISIS' button and capture during processing" "crisis-processing-demo.png"

# Screenshot 3
Wait-ForScreenshot "Capture the transformed message card with SHIELDED badge" "decoded-inbox.png"

# Screenshot 4
Wait-ForScreenshot "Navigate to Calendar section and capture work blocks" "calendar-blocks.png"

# Screenshot 5
Wait-ForScreenshot "Navigate to Drafts section and capture diplomat response" "diplomat-draft.png"

Write-Host ""
Write-Host "✅ Screenshot capture process complete!" -ForegroundColor Green
Write-Host "📁 Check the screenshots/ directory for your captured images" -ForegroundColor Cyan