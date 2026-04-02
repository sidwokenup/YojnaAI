import asyncio
import json
import argparse
from pathlib import Path
from playwright.async_api import async_playwright
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DATA_DIR = Path("data")
RAW_HTML_DIR = DATA_DIR / "raw_html"
URLS_FILE = DATA_DIR / "scheme_urls.json"
LOG_FILE = DATA_DIR / "crawled_log.txt"

BASE_URL = "https://www.myscheme.gov.in"
SEARCH_URL = "https://www.myscheme.gov.in/search"

async def discover_schemes():
    """Crawls the search page to find all scheme URLs."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Use a real user agent to avoid detection/mobile view
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        page = await context.new_page()
        
        logging.info(f"Navigating to {SEARCH_URL}")
        await page.goto(SEARCH_URL, timeout=60000)
        await page.wait_for_load_state("networkidle")
        
        all_schemes = set()
        page_num = 1
        
        while True:
            logging.info(f"Processing page {page_num}...")
            
            # Extract scheme links
            links = await page.evaluate('''() => {
                return Array.from(document.querySelectorAll('a[href^="/schemes/"]'))
                    .map(a => a.getAttribute('href'));
            }''')
            
            new_links = set(links)
            if not new_links:
                logging.warning("No scheme links found on this page.")
            
            prev_count = len(all_schemes)
            all_schemes.update(new_links)
            current_count = len(all_schemes)
            
            logging.info(f"Found {len(new_links)} schemes on page {page_num}. Total unique: {current_count}")
            
            # Stop if we haven't found new items in 3 consecutive attempts
            # (Logic to be added if needed, for now just continue)
            
            # Scroll strategy: Keyboard Press End (Most robust)
            try:
                logging.info("Pressing End key to scroll...")
                await page.keyboard.press("End")
                await asyncio.sleep(5) # Wait longer for load
                
                # Also try scrolling #scrollDiv if it exists
                scroll_div = page.locator("#scrollDiv")
                if await scroll_div.count() > 0:
                    await scroll_div.evaluate("el => el.scrollTop = el.scrollHeight")
                    await asyncio.sleep(2)
            except Exception as e:
                logging.warning(f"Scroll failed: {e}")

            # Check if we found more items after scroll
            post_scroll_links = await page.evaluate('''() => {
                return Array.from(document.querySelectorAll('a[href^="/schemes/"]'))
                    .map(a => a.getAttribute('href'));
            }''')
            
            # Check for NEW unique links that we haven't seen before
            found_new = False
            for link in post_scroll_links:
                if link not in all_schemes:
                    found_new = True
                    break
            
            if found_new:
                # Update our main set with the new findings
                # We don't add them here to all_schemes because the loop top will do it, 
                # but we need to know if we should continue.
                # Actually, let's just continue and let the loop top handle the update.
                logging.info(f"Infinite scroll triggered. Found new items.")
                page_num += 1
                continue
            
            # If scroll didn't work, look for Next/Load More buttons OR Links (a tags)
            try:
                # Try explicit 'Next' button or link
                # We check both button and anchor tag
                next_btn = page.locator("button[aria-label='Next'], button:has-text('Next'), .pagination-next, a:has-text('Next')")
                load_more = page.locator("button:has-text('Load More'), a:has-text('Load More')")
                
                if await next_btn.count() > 0 and await next_btn.first.is_visible():
                     if await next_btn.first.is_disabled():
                         logging.info("Next button is disabled. Reached end of results.")
                         break
                     logging.info("Clicking Next button...")
                     await next_btn.first.click()
                     await page.wait_for_load_state("networkidle")
                     await asyncio.sleep(2)
                     page_num += 1
                     continue
                     
                elif await load_more.count() > 0 and await load_more.first.is_visible():
                     logging.info("Found 'Load More' button. Clicking...")
                     await load_more.first.click()
                     await page.wait_for_load_state("networkidle")
                     await asyncio.sleep(2)
                     page_num += 1
                     continue
                
                else:
                    logging.info("No Next/Load More button found and scroll didn't load new items. assuming end.")
                    break
                        
            except Exception as e:
                logging.error(f"Error navigating: {e}")
                break
                
        # Save results
        DATA_DIR.mkdir(exist_ok=True)
        full_urls = [BASE_URL + s if not s.startswith("http") else s for s in all_schemes]
        
        with open(URLS_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(full_urls), f, indent=2)
            
        logging.info(f"✅ Saved {len(full_urls)} scheme URLs to {URLS_FILE}")
        await browser.close()

async def dump_schemes(limit=None, delay=2):
    """Visits each scheme URL and saves the HTML."""
    if not URLS_FILE.exists():
        logging.error(f"URL list not found: {URLS_FILE}. Run --mode discover first.")
        return

    with open(URLS_FILE, "r", encoding="utf-8") as f:
        urls = json.load(f)

    # Load crawled log
    crawled = set()
    if LOG_FILE.exists():
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            crawled = set(line.strip() for line in f)
            
    logging.info(f"Found {len(urls)} URLs. Already crawled: {len(crawled)}")
    
    to_crawl = [u for u in urls if u not in crawled]
    
    if limit:
        logging.info(f"Limit set to {limit}. Processing next {limit} items.")
        to_crawl = to_crawl[:limit]
        
    RAW_HTML_DIR.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        for i, url in enumerate(to_crawl):
            slug = url.split("/")[-1]
            try:
                logging.info(f"[{i+1}/{len(to_crawl)}] Dumping: {slug}")
                await page.goto(url, timeout=60000)
                
                # Wait for key elements to ensure SPA is fully loaded
                # We wait for the "Sources And References" or generic footer
                try:
                    await page.wait_for_selector("text=Sources And References", timeout=10000)
                except:
                    # Fallback if that specific section is missing
                    await page.wait_for_load_state("networkidle")
                
                # Scroll to bottom to trigger any lazy loading
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(delay) # Wait for render and throttle
                
                content = await page.content()
                
                out_path = RAW_HTML_DIR / f"{slug}.html"
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                
                # Log success
                with open(LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(f"{url}\n")
                    
            except Exception as e:
                logging.error(f"Failed to dump {url}: {e}")
                
        await browser.close()

def main():
    parser = argparse.ArgumentParser(description="YOJNA AI - Scheme Crawler")
    parser.add_argument("--mode", choices=["discover", "dump"], required=True, help="Mode: discover (find URLs) or dump (save HTML)")
    parser.add_argument("--limit", type=int, help="Limit number of schemes to dump in this run")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay in seconds between requests (dump mode)")
    
    args = parser.parse_args()
    
    if args.mode == "discover":
        asyncio.run(discover_schemes())
    elif args.mode == "dump":
        asyncio.run(dump_schemes(limit=args.limit, delay=args.delay))

if __name__ == "__main__":
    main()
