"""
Day 054 - Autonomous Translator Agent
src/watcher.py

Monitors target HTML pages for new article links and manages state tracking.
"""

import json
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin, urlparse

STATE_FILE = "watcher_state.json"

def load_processed_urls(state_path: Path) -> set:
    """Loads already translated/processed URLs from state storage."""
    if not state_path.exists():
        return set()
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        return set(data.get("processed", []))
    except Exception:
        return set()

def save_processed_urls(state_path: Path, processed_set: set):
    """Saves processed URLs back to persistent storage."""
    data = {"processed": list(processed_set)}
    state_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def find_new_links(homepage_url: str, state_path: Path, max_links: int = 3) -> list:
    """Crawls target page to find links that haven't been translated yet."""
    processed = load_processed_urls(state_path)
    new_links = []
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(homepage_url, headers=headers, timeout=10)
        if response.status_code != 200:
            return []
            
        soup = BeautifulSoup(response.content, "html.parser")
        domain = urlparse(homepage_url).netloc
        
        # Look for article-style or standard links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            abs_url = urljoin(homepage_url, href).split("#")[0]
            
            # Simple heuristic: only process same-domain sub-pages, ignore root
            parsed_abs = urlparse(abs_url)
            if parsed_abs.netloc == domain and len(parsed_abs.path) > 3:
                if abs_url not in processed and abs_url not in new_links:
                    new_links.append(abs_url)
                    if len(new_links) >= max_links:
                        break
    except Exception as e:
        print(f"⚠️ Watcher link scan failed: {e}")
        
    return new_links
