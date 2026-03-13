#!/usr/bin/env python3
"""
Automated screenshot capture for Momentum dashboard
Requires: pip install playwright
Setup: playwright install chromium
"""

import asyncio
import os
from playwright.async_api import async_playwright

SCREENSHOTS_DIR = "screenshots"
BASE_URL = "http://localhost:3000"

async def capture_screenshots():
    """Capture all required screenshots for the submission article."""
    
    # Ensure screenshots directory exists
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=False)  # Set to True for headless
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            device_scale_factor=1
        )
        page = await context.new_page()
        
        try:
            # Navigate to dashboard
            await page.goto(BASE_URL)
            await page.wait_for_load_state('networkidle')
            
            print("📸 Capturing screenshots...")
            
            # 1. Dashboard Overview - ADHD Focus Mode
            print("1. Capturing dashboard with ADHD mode...")
            # Navigate to profile and enable ADHD mode
            await page.click('text=Profile')
            await page.wait_for_timeout(1000)
            
            # Toggle ADHD mode if not already enabled
            adhd_toggle = page.locator('[data-testid="adhd-toggle"]')
            if await adhd_toggle.is_visible():
                await adhd_toggle.click()
                await page.wait_for_timeout(2000)  # Wait for animation
            
            # Go back to inbox
            await page.click('text=Inbox')
            await page.wait_for_timeout(1000)
            
            await page.screenshot(path=f"{SCREENSHOTS_DIR}/dashboard-adhd-mode.png")
            
            # 2. Crisis Message Processing Demo
            print("2. Capturing crisis processing demo...")
            crisis_button = page.locator('text=⚡ SIMULATE INBOUND CRISIS')
            if await crisis_button.is_visible():
                await crisis_button.click()
                await page.wait_for_timeout(2000)  # Wait for processing animation
                await page.screenshot(path=f"{SCREENSHOTS_DIR}/crisis-processing-demo.png")
                
                # Wait for demo to complete
                await page.wait_for_timeout(8000)
            
            # 3. Decoded Inbox - Message Transformation
            print("3. Capturing decoded inbox...")
            await page.screenshot(path=f"{SCREENSHOTS_DIR}/decoded-inbox.png")
            
            # 4. Calendar Integration
            print("4. Capturing calendar blocks...")
            await page.click('text=Calendar')
            await page.wait_for_timeout(1000)
            await page.screenshot(path=f"{SCREENSHOTS_DIR}/calendar-blocks.png")
            
            # 5. Diplomat Draft Response
            print("5. Capturing diplomat drafts...")
            await page.click('text=Drafts')
            await page.wait_for_timeout(1000)
            await page.screenshot(path=f"{SCREENSHOTS_DIR}/diplomat-draft.png")
            
            print("✅ All screenshots captured successfully!")
            
        except Exception as e:
            print(f"❌ Error capturing screenshots: {e}")
            
        finally:
            await browser.close()

if __name__ == "__main__":
    print("🚀 Starting automated screenshot capture...")
    print("📋 Make sure the dashboard is running at http://localhost:3000")
    
    # Run the async function
    asyncio.run(capture_screenshots())