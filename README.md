# Browser Automation Tool

Python-based browser automation using **Selenium + undetected-chromedriver + axe-core**.

This tool provides a CLI interface for browser automation, designed to replace Playwright-based automation with better stealth capabilities.

## Features

- **Stealth Browsing**: Uses `undetected-chromedriver` to bypass bot detection
- **Accessibility Testing**: Integrated `axe-core` for WCAG compliance scanning
- **CLI Interface**: Simple command-line interface similar to Playwright's agent-browser
- **Python-based**: Easy to extend and integrate with other Python tools

## Installation

### 1. Install Dependencies

```bash
cd /home/hijirii/.openclaw/workspace/browser-automation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Install Chrome/Chromium

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install chromium-browser
```

**Or download Chrome:**
```bash
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
```

### 3. Verify Installation

```bash
chromium --version
# or
google-chrome --version
```

## Usage

### Basic Commands

```bash
# Open a URL
python -m src.cli open https://example.com

# Click an element
python -m src.cli click "#submit-button"
python -m src.cli click "//button[text()='Submit']"

# Type text
python -m src.cli type "#email" "test@example.com"

# Fill form field
python -m src.cli fill "#password" "secret123"

# Get page title
python -m src.cli title

# Get current URL
python -m src.cli url

# Take screenshot
python -m src.cli screenshot
python -m src.cli screenshot my-screenshot.png

# Get accessibility tree (simplified)
python -m src.cli snapshot

# Run accessibility scan with axe-core
python -m src.cli scan-a11y

# Close browser
python -m src.cli close
```

### With Options

```bash
# Run in headless mode
python -m src.cli open https://example.com --headless

# Disable stealth mode (not recommended)
python -m src.cli open https://example.com --no-stealth
```

## API Usage

```python
from src.cli import BrowserDriver

# Initialize browser
driver = BrowserDriver(headless=False, stealth=True)

# Navigate
driver.get("https://example.com")

# Interact
driver.fill("#email", "test@example.com")
driver.click("#submit")

# Get accessibility info
tree = driver.get_accessibility_tree()

# Run accessibility scan
results = driver.run_a11y_scan()

# Close
driver.close()
```

## Comparison: Playwright vs Selenium+undetected-chromedriver

| Feature | Playwright (agent-browser) | Selenium+undetected-chromedriver |
|---------|---------------------------|--------------------------------|
| Language | JavaScript/TypeScript | Python |
| Stealth | JavaScript injection | Binary patch |
| Bot Detection | Moderate | High |
| Accessibility | Built-in | axe-core integration |
| Speed | Faster | Slower |
| Stability | Good | Good (with stealth) |
| Ease of Extension | Moderate | High (Python ecosystem) |

## Accessibility Scanning

The tool integrates `axe-core` for comprehensive accessibility testing:

```bash
# Run accessibility scan
python -m src.cli scan-a11y

# Output includes:
# - WCAG violations
# - Impact levels (critical, serious, moderate, minor)
# - Help URLs for each issue
# - Affected element selectors
```

## File Structure

```
browser-automation/
├── src/
│   └── cli.py           # Main CLI tool
├── requirements.txt      # Dependencies
├── README.md           # This file
└── tests/              # Test files (to be added)
```

## Advantages of This Approach

1. **Better Stealth**: `undetected-chromedriver` patches the Chrome binary directly
2. **Python Ecosystem**: Easy integration with ML/AI tools
3. **axe-core Integration**: Comprehensive accessibility testing
4. **Simple CLI**: Similar interface to Playwright-based tools

## Limitations

- Requires Chrome/Chromium browser
- Slightly slower than Playwright
- More memory usage than Playwright

## Testing Results (2026-02-14)

✅ **ARM64 environment tested successfully:**
- Chromium 144.0.7559.132 (snap)
- ChromeDriver 144.0.7559.132
- Basic navigation: ✅
- Screenshot: ✅
- Title/URL: ✅

⚠️ **Notes:**
- undetected-chromedriver not compatible with ARM64 → Falls back to regular Selenium
- axe-core integration needs fix (API issue)
