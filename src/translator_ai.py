"""
Day 054 - Autonomous Translator Agent
src/translator_ai.py

Parses target HTML pages, translates content with format-preservation via OpenAI, and saves files.
CLI entry point.
"""

import os
import sys
import requests
from bs4 import BeautifulSoup
from pathlib import Path
import openai
from dotenv import load_dotenv

from .watcher import find_new_links, save_processed_urls, load_processed_urls, STATE_FILE

load_dotenv()

def translate_html_content(raw_html: str, target_lang: str) -> str:
    """Queries OpenAI to translate HTML body elements preserving structural markup tag names."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        print("Error: OPENAI_API_KEY not set.")
        sys.exit(1)
        
    client = openai.OpenAI(api_key=key)
    
    # Extract body content to reduce token limits
    soup = BeautifulSoup(raw_html, "html.parser")
    body = soup.body
    body_html = str(body) if body else raw_html
    body_html = body_html[:15000] # Cap text limits
    
    system_prompt = (
        f"You are a professional localization translator. Translate the provided HTML content into: {target_lang}.\n"
        "Rules:\n"
        "1. DO NOT translate, change, or remove any HTML tags, classes, IDs, image sources, or href targets.\n"
        "2. Translate all text nodes, retaining formatting tags like <strong>, <em>, and links <a>.\n"
        "3. Provide natural translations for idioms and cultural phrases rather than word-for-word conversions.\n"
        "4. Return ONLY the translated HTML content."
    )
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": body_html}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"⚠️ OpenAI HTML Translation failed: {e}")
        return body_html

def main():
    print("⚖️ LEGAL DISCLAIMER: Ensure you have explicit permission or licensing rights before translating and syndicating third-party articles.\n")
    
    if len(sys.argv) < 3:
        print("Usage: python -m translator_ai [homepage_url] [target_language] [output_directory]")
        print("Example: python -m translator_ai https://example.es English ./output")
        sys.exit(1)
        
    homepage = sys.argv[1]
    target_lang = sys.argv[2]
    out_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("./translated_posts")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    state_path = out_dir / STATE_FILE
    new_urls = find_new_links(homepage, state_path)
    
    if not new_urls:
        print("ℹ️ Watcher checked: No new foreign articles found.")
        sys.exit(0)
        
    processed_set = load_processed_urls(state_path)
    
    for url in new_urls:
        print(f"\n🕷️ Scraped new article link: {url}")
        try:
            res = requests.get(url, timeout=10)
            if res.status_code != 200:
                continue
                
            print(f"🧠 Translating HTML body to {target_lang}...")
            translated_html = translate_html_content(res.text, target_lang)
            
            # Save file
            filename = url.strip("/").split("/")[-1]
            if not filename.endswith(".html"):
                filename += ".html"
                
            out_file = out_dir / filename
            out_file.write_text(translated_html, encoding="utf-8")
            
            print(f"🎉 Saved localization translation: {out_file}")
            processed_set.add(url)
        except Exception as e:
            print(f"❌ Failed to process {url}: {e}")
            
    save_processed_urls(state_path, processed_set)

if __name__ == "__main__":
    main()
