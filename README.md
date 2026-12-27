# Autonomous Translator Agent: Website Translation Sketch, Honest Limits

A small Python sketch that scans a homepage for unseen same domain links, fetches up to three pages, asks a language model to translate the body HTML into a target language while preserving markup, and saves each result as an HTML file with a JSON state file of processed addresses.

Write-up with honest limits: https://muhammadrauf.com/autonomous-translator-agent-website-translation/

## Honest scope

- Credit: watcher and translator split into two modules, state persistence, legal disclaimer printed every run, specific prompt rules for tags and idioms, fetch timeouts, non 200 article responses skipped, output folder created.
- Not autonomous: one scan per manual run, no interval, loop or scheduler. A non 200 or unreachable homepage returns an empty list and the run reports no new articles, verified, so failure and a quiet day look identical.
- The watcher cannot tell articles from navigation. Login and category links are returned as new articles, verified. Same story with different tracking parameters counts again, www and subdomain links are skipped, short paths ignored, first three links in page order win. No feed, sitemap, date or article markup check.
- Body only: head, title, meta and language attribute are dropped, verified in the sent prompt. Navigation, banners, comments and scripts are translated with the article. Relative image and link addresses stay relative and break wherever the file is hosted.
- Long pages are sliced at 15,000 characters mid word with no warning, verified. Replies are capped at 2,000 tokens with truncation unchecked. No chunking, completeness check, cost estimate or cache.
- Provider failure returns the original foreign text, which is saved as the translation, celebrated and marked processed forever, verified. Empty replies save empty files the same way. Missing key is discovered mid batch and exits before state is saved, so earlier articles are retranslated and rebilled next run.
- The reply is trusted verbatim: Markdown fences and a script tag in a stubbed reply came back unchanged, verified. No fence stripping, parse check, link verification or sanitisation. Page content is unfenced, target language is interpolated into the system prompt, verified. No glossary, source language, back translation or review queue.
- Corrupt state silently resets history, verified. String state loads as a set of characters, verified. State writes are not atomic. Filenames come from the last address segment: query strings land in filenames and same slug pages overwrite each other, verified. No date or language suffix, no provenance stamp. README and licence were empty, MIT added.

## Installation

```bash
git clone https://github.com/muhammadrauf786/Autonomous-Translator-Agent.git
cd Autonomous-Translator-Agent
pip install -r requirements.txt
# Create a .env file with OPENAI_API_KEY, then:
python -m src.translator_ai "https://example.es" English ./translated_posts
```

Run it as a module as shown. The usage line printed by the tool names the wrong module path.

## Usage

Only translate sites you own or have explicit permission or licensing rights to syndicate. Read every output file before publishing: on provider failure the file contains the untranslated original, and long articles may be truncated without any marker.

## Testing

Syntax checks passed on all three Python files on 28 December 2026. Watcher, state loader and translator executed directly with stubbed dependencies covering navigation links as articles, tracking duplicates, www exclusion, non 200 homepage, corrupt and string state, body only prompt, 15,000 character slice, fenced script reply, provider failure returning the original, empty reply, language injection and filename collisions. Existing test suite not run, pytest, model library, dotenv and HTML parser are not installed. No live scan or model call made.

## Build order

1. Fail loudly on provider errors, never save the original as a translation, never mark failures processed.
2. Key check before scanning, state saved after each article, atomic state writes with backup.
3. Feed or sitemap article discovery, navigation exclusion, address normalisation.
4. Article element extraction, complete document output, absolute link and image rewriting.
5. Section chunking, truncation checks, reply parsing and sanitisation, fenced page content.
6. Glossary, provenance, attribution, human review queue, failure path tests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Keep failure behaviour and honest limits explicit in any change.

## License

MIT, see [LICENSE](LICENSE).
