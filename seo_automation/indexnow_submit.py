"""
indexnow_submit.py
Ping IndexNow endpoint (Bing) with freshly updated URLs.
"""
import os, json, requests

BASE_URL = os.environ.get("BASE_URL", "https://example.com")
KEY = os.environ.get("INDEXNOW_KEY", "change-me")
KEY_LOCATION = os.environ.get("INDEXNOW_KEY_LOCATION", f"{BASE_URL.rstrip('/')}/{KEY}.txt")

def submit(urls):
    endpoint = "https://api.indexnow.org/indexnow"
    payload = {"host": BASE_URL.replace("https://","").replace("http://","").rstrip("/"),
               "key": KEY,
               "keyLocation": KEY_LOCATION,
               "urlList": urls}
    r = requests.post(endpoint, json=payload, timeout=20)
    print("IndexNow:", r.status_code, r.text[:200])

if __name__=="__main__":
    # Example usage: submit home + sitemap
    submit([BASE_URL.rstrip("/"), f"{BASE_URL.rstrip('/')}/sitemap.xml"])
