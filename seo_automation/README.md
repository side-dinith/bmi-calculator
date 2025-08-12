# SEO Automation Toolkit

This folder was added by ChatGPT to help you scale programmatic SEO, schema, internal links, and indexing.

## Quickstart (local)

```bash
cd seo_automation
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export BASE_URL="https://example.com"  # set to your real domain
python page_generator.py
python sitemap_generator.py
```

## IndexNow (Bing, Naver, Seznam)
Set `INDEXNOW_KEY` and `INDEXNOW_KEY_LOCATION` env vars and upload a matching key file at `/{KEY}.txt`. See Bing docs.

## Notes
- Google Indexing API **is only** for JobPosting and Livestream pages; use sitemaps and normal crawling for other content.
- FAQ rich results visibility is limited; keep FAQs for users first.
