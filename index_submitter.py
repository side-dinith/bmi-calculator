#!/usr/bin/env python3
"""
index_submitter.py
Submit or ping newly created URLs to search engines.
Notes:
- Google Indexing API officially supports JobPosting/LiveStream pages; many still use it to request recrawl.
- Prefer submitting/re-submitting your sitemap in Search Console and use "URL Inspection" API.
- You must create service account credentials and grant access to your property.
"""
import os, json, argparse, requests

def ping_bing(url):
    # Bing's URL submission endpoint (requires API key from Bing Webmaster Tools)
    endpoint = "https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlbatch?apikey={key}"
    key = os.environ.get("BING_API_KEY")
    if not key:
        print("Set BING_API_KEY env var to use Bing submission."); return
    data = {"siteUrl": os.environ.get("SITE_URL","https://example.com"), "urlList": [url]}
    resp = requests.post(endpoint.format(key=key), json=data, timeout=20)
    print("Bing:", resp.status_code, resp.text[:200])

def ping_yandex(url):
    # Yandex webmaster indexnow or ping
    print("Yandex ping not implemented; submit via IndexNow or Yandex.Webmaster UI.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--urls", nargs="+", required=True, help="absolute URLs to submit")
    args = ap.parse_args()
    for u in args.urls:
        ping_bing(u)
        ping_yandex(u)
    print("Done.")

if __name__ == "__main__":
    main()
