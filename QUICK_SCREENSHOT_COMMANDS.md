# Quick Screenshot Commands (Windows)

## Method 1: Windows Snipping Tool
```powershell
# Open Snipping Tool
snippingtool

# Or use the new Snip & Sketch
ms-screenclip:
```

## Method 2: PowerShell Screenshot Function
```powershell
# Create a screenshot function
function Take-Screenshot {
    param($filename)
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bitmap = New-Object System.Drawing.Bitmap $screen.Width, $screen.Height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
    
    $bitmap.Save("screenshots/$filename", [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose()
    $bitmap.Dispose()
    
    Write-Host "Screenshot saved: screenshots/$filename"
}

# Usage examples:
Take-Screenshot "dashboard-adhd-mode.png"
Take-Screenshot "crisis-processing-demo.png"
Take-Screenshot "decoded-inbox.png"
Take-Screenshot "calendar-blocks.png"
Take-Screenshot "diplomat-draft.png"
```

## Method 3: Browser Developer Tools
1. Open Chrome DevTools (F12)
2. Press Ctrl+Shift+P
3. Type "screenshot"
4. Select "Capture full size screenshot"

## Method 4: Third-Party Tools
- **Greenshot** (free): https://getgreenshot.org/
- **LightShot** (free): https://prnt.sc/
- **Snagit** (paid): https://www.techsmith.com/screen-capture.html

## Keyboard Shortcuts
- **Win + Shift + S**: Windows Snip & Sketch
- **Win + PrtScn**: Full screen to Pictures folder
- **Alt + PrtScn**: Active window to clipboard