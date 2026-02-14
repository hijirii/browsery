#!/usr/bin/env python3
"""
Browser Automation CLI Tool
Python-based browser automation using undetected-chromedriver + axe-core

This tool provides a CLI interface for browser automation similar to agent-browser,
but uses Selenium + undetected-chromedriver for better stealth capabilities,
and integrates axe-core for accessibility testing.

Commands:
    open <url>           - Navigate to URL
    click <selector>     - Click element
    type <selector> <text> - Type text
    fill <selector> <text> - Fill input field
    screenshot [path]   - Take screenshot
    snapshot            - Get accessibility tree
    scan-a11y           - Run accessibility scan with axe-core
    close               - Close browser

Usage:
    python -m browser_automation.cli open https://example.com
    python -m browser_automation.cli click "#submit"
    python -m browser_automation.cli screenshot
    python -m browser_automation.cli scan-a11y
"""

import sys
import os
import json
import time
import argparse
import signal
from typing import Optional, Dict, Any, List

# Browser automation imports
try:
    import undetected_chromedriver as uc
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.common.action_chains import ActionChains
    UNDETECTED_AVAILABLE = True
except ImportError as e:
    UNDETECTED_AVAILABLE = False
    print(f"Warning: undetected-chromedriver not available: {e}")
    print("Install with: pip install undetected-chromedriver")

# Try regular selenium as fallback
try:
    from selenium import webdriver
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# Accessibility testing imports
try:
    from axe_selenium_python import Axe
    AXE_AVAILABLE = True
except ImportError as e:
    AXE_AVAILABLE = False
    print(f"Warning: axe-core not available: {e}")
    print("Install with: pip install axe-selenium-python")

class BrowserDriver:
    """Browser driver wrapper using undetected-chromedriver"""
    
    def __init__(self, headless: bool = False, stealth: bool = True):
        self.driver = None
        self.headless = headless
        self.stealth = stealth
        self._init_driver()
    
    def _init_driver(self):
        """Initialize the browser driver"""
        # Try undetected-chromedriver first, fall back to regular Selenium
        driver = None
        
        if UNDETECTED_AVAILABLE:
            try:
                options = uc.ChromeOptions()
                if self.headless:
                    options.add_argument('--headless=new')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                options.add_argument('--window-size=1920,1080')
                options.add_argument('--lang=en-US')
                options.binary_location = '/usr/bin/chromium-browser'
                driver = uc.Chrome(options=options, version_main=None)
            except Exception as e:
                print(f"undetected-chromedriver failed: {e}")
        
        # Fall back to regular Selenium with system Chromium
        if driver is None and SELENIUM_AVAILABLE:
            try:
                from selenium.webdriver.chrome.service import Service
                options = ChromeOptions()
                if self.headless:
                    options.add_argument('--headless=new')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                options.add_argument('--window-size=1920,1080')
                options.add_argument('--lang=en-US')
                options.binary_location = '/usr/bin/chromium-browser'
                service = Service('/usr/bin/chromedriver')
                driver = webdriver.Chrome(service=service, options=options)
                print("Using regular Selenium with system Chromium")
            except Exception as e:
                print(f"Selenium failed: {e}")
        
        if driver is None:
            raise RuntimeError("Could not initialize any browser driver")
        
        self.driver = driver
        self.driver.implicitly_wait(10)
    
    def get(self, url: str):
        """Navigate to URL"""
        self.driver.get(url)
    
    def find_element(self, selector: str):
        """Find element by selector"""
        if selector.startswith('#'):
            return self.driver.find_element(By.ID, selector[1:])
        elif selector.startswith('.'):
            return self.driver.find_element(By.CLASS_NAME, selector[1:])
        elif selector.startswith('//') or selector.startswith('/'):
            return self.driver.find_element(By.XPATH, selector)
        else:
            return self.driver.find_element(By.CSS_SELECTOR, selector)
    
    def find_elements(self, selector: str):
        """Find multiple elements by selector"""
        if selector.startswith('#'):
            return self.driver.find_elements(By.ID, selector[1:])
        elif selector.startswith('.'):
            return self.driver.find_elements(By.CLASS_NAME, selector[1:])
        elif selector.startswith('//') or selector.startswith('/'):
            return self.driver.find_elements(By.XPATH, selector)
        else:
            return self.driver.find_elements(By.CSS_SELECTOR, selector)
    
    def click(self, selector: str, index: int = 0):
        """Click on element"""
        elements = self.find_elements(selector)
        if elements and index < len(elements):
            elements[index].click()
        else:
            raise ValueError(f"Element not found: {selector}")
    
    def type(self, selector: str, text: str, clear: bool = True):
        """Type text into element"""
        element = self.find_element(selector)
        if clear:
            element.clear()
        element.send_keys(text)
    
    def fill(self, selector: str, value: str):
        """Fill input field"""
        element = self.find_element(selector)
        element.clear()
        element.send_keys(value)
    
    def press(self, key: str):
        """Press keyboard key"""
        key_map = {
            'Enter': Keys.RETURN,
            'Tab': Keys.TAB,
            'Escape': Keys.ESCAPE,
            'Backspace': Keys.BACK_SPACE,
            'Delete': Keys.DELETE,
            'Control': Keys.CONTROL,
            'Alt': Keys.ALT,
            'Shift': Keys.SHIFT,
        }
        self.driver.find_element(By.TAG_NAME, 'body').send_keys(key_map.get(key, key))
    
    def screenshot(self, path: Optional[str] = None):
        """Take screenshot"""
        if path is None:
            path = f"screenshot_{int(time.time())}.png"
        self.driver.save_screenshot(path)
        return path
    
    def get_title(self):
        """Get page title"""
        return self.driver.title
    
    def get_url(self):
        """Get current URL"""
        return self.driver.current_url
    
    def get_accessibility_tree(self) -> Dict[str, Any]:
        """Get simplified accessibility tree"""
        tree = {
            'title': self.get_title(),
            'url': self.get_url(),
            'elements': []
        }
        
        # Get main elements
        try:
            # Find interactive elements
            elements = self.driver.find_elements(By.XPATH, 
                "//button | //a | //input | //select | //textarea | //h1 | //h2 | //h3 | //p | //div[@role]")
            
            for elem in elements[:50]:  # Limit to first 50 elements
                try:
                    elem_info = {
                        'tag': elem.tag_name,
                        'text': elem.text[:50] if elem.text else '',
                        'id': elem.get_attribute('id') or '',
                        'class': elem.get_attribute('class') or '',
                        'role': elem.get_attribute('role') or '',
                        'type': elem.get_attribute('type') or '',
                        'placeholder': elem.get_attribute('placeholder') or '',
                    }
                    
                    # Get visible text
                    if elem.is_displayed() and elem_info['text']:
                        tree['elements'].append(elem_info)
                except:
                    pass
        except Exception as e:
            print(f"Error getting accessibility tree: {e}")
        
        return tree
    
    def run_a11y_scan(self) -> Dict[str, Any]:
        """Run accessibility scan with axe-core"""
        if not AXE_AVAILABLE:
            return {'error': 'axe-core not available'}
        
        try:
            axe = Axe(self.driver)
            results = axe.execute()
            return results
        except Exception as e:
            return {'error': str(e)}
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()


def run_accessibility_scan(driver: BrowserDriver) -> str:
    """Run accessibility scan and return formatted report"""
    results = driver.run_a11y_scan()
    
    if 'error' in results:
        return f"Error: {results['error']}"
    
    report_lines = []
    report_lines.append("=" * 60)
    report_lines.append("ACCESSIBILITY SCAN RESULTS")
    report_lines.append("=" * 60)
    
    violations = results.get('violations', [])
    report_lines.append(f"\nTotal Violations: {len(violations)}")
    
    if violations:
        for i, v in enumerate(violations[:10], 1):  # Show first 10
            report_lines.append(f"\n{i}. {v.get('id', 'Unknown')}")
            report_lines.append(f"   Impact: {v.get('impact', 'unknown')}")
            report_lines.append(f"   Description: {v.get('description', 'N/A')[:100]}")
            report_lines.append(f"   Help: {v.get('helpUrl', 'N/A')}")
    else:
        report_lines.append("\n✅ No accessibility violations found!")
    
    report_lines.append("=" * 60)
    
    return "\n".join(report_lines)


def main():
    parser = argparse.ArgumentParser(
        description="Browser Automation CLI - Selenium + undetected-chromedriver + axe"
    )
    parser.add_argument('command', choices=[
        'open', 'click', 'type', 'fill', 'screenshot', 
        'snapshot', 'scan-a11y', 'close', 'get', 'title', 'url'
    ])
    parser.add_argument('args', nargs='*', help='Command arguments')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--no-stealth', action='store_true', help='Disable stealth mode')
    
    args = parser.parse_args()
    
    # Global driver instance
    global driver
    
    try:
        if args.command == 'open':
            if len(args.args) < 1:
                print("Error: open requires a URL")
                sys.exit(1)
            
            url = args.args[0]
            driver = BrowserDriver(headless=args.headless, stealth=not args.no_stealth)
            driver.get(url)
            print(f"✓ Opened: {url}")
        
        elif args.command == 'click':
            if len(args.args) < 1:
                print("Error: click requires a selector")
                sys.exit(1)
            selector = args.args[0]
            driver.click(selector)
            print(f"✓ Clicked: {selector}")
        
        elif args.command == 'type':
            if len(args.args) < 2:
                print("Error: type requires selector and text")
                sys.exit(1)
            selector, text = args.args[0], ' '.join(args.args[1:])
            driver.type(selector, text)
            print(f"✓ Typed: {text[:50]}... into {selector}")
        
        elif args.command == 'fill':
            if len(args.args) < 2:
                print("Error: fill requires selector and value")
                sys.exit(1)
            selector, value = args.args[0], ' '.join(args.args[1:])
            driver.fill(selector, value)
            print(f"✓ Filled: {value[:50]}... into {selector}")
        
        elif args.command == 'screenshot':
            path = args.args[0] if args.args else None
            result = driver.screenshot(path)
            print(f"✓ Screenshot saved: {result}")
        
        elif args.command == 'snapshot':
            tree = driver.get_accessibility_tree()
            print(json.dumps(tree, indent=2))
        
        elif args.command == 'scan-a11y':
            report = run_accessibility_scan(driver)
            print(report)
        
        elif args.command == 'close':
            driver.close()
            print("✓ Browser closed")
        
        elif args.command == 'get':
            if len(args.args) < 1:
                print("Error: get requires a URL")
                sys.exit(1)
            driver.get(args.args[0])
            print(f"✓ Navigated to: {args.args[0]}")
        
        elif args.command == 'title':
            print(driver.get_title())
        
        elif args.command == 'url':
            print(driver.get_url())
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
