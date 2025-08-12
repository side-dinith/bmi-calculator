# SEO Upgrade Pack for BMI Site

This folder contains:
- Updated HTML files (core pages) with **FAQ blocks**, **internal linking**, and **JSON-LD schema**.
- **Programmatic SEO variant pages** (e.g., `bmi-calculator-for-women.html`, `bmi-calculator-in-kg.html`, etc.).
- `sitemap.xml` and `robots.txt`.
- Helper scripts:
  - `content_generator.py` → uses OpenAI to generate FAQs/intro content (set `OPENAI_API_KEY`).
  - `page_generator.py` → builds many pages from JSON content files.
  - `schema_injector.py` → injects JSON-LD into existing pages.
  - `index_submitter.py` → pings Bing/Yandex; see comments for Search Console options.
- `variations.csv` → starting list of page variations.

## Quick Start
1) Deploy `generated_site` to your hosting (Netlify, Vercel, Cloudflare Pages, etc.).
2) Update your domain in `sitemap.xml` and `robots.txt` (replace `https://example.com`). Submit the sitemap in Google Search Console.
3) Optional: generate more pages
   ```bash
   export OPENAI_API_KEY=YOUR_KEY
   python3 content_generator.py --csv variations.csv --outdir generated_content
   python3 page_generator.py --content-dir generated_content --outdir out_pages
   # copy out_pages/*.html into your site folder and rebuild sitemap
   ```
4) Auto-internal linking: every page includes a **Related calculators & guides** section.
5) Indexing: use Search Console to request indexing or run `index_submitter.py` for Bing (requires API key).

## Notes
- All schema is JSON-LD (`FAQPage` + `WebApplication`).
- CSS tweaks were appended to `styles.css`.
- You can connect a GitHub Action/Cron to re-run content generation weekly and touch pages so they stay fresh.
- Add `hreflang` if you generate translated versions at scale.
- Remember to customize titles/descriptions per page for best CTR.

_Last updated: 2025-08-08_
