"""Read-only public-site check. Does not click ads or change the site."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
from datetime import datetime, timezone
import hashlib
import time

BASE = "https://ghibli5454-prog.github.io/akiba/"
class Page(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.links = set()
        self.feed(body.decode("utf-8"))
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.add(urljoin(BASE, href))

def get(path):
    url = urljoin(BASE, path)
    with urlopen(Request(url, headers={"User-Agent":"AKIBA-Public-Health/1.0", "Cache-Control":"no-cache"}), timeout=15) as r:
        if r.status != 200 or r.geturl() != url:
            raise RuntimeError(f"Unexpected response: {r.status} {r.geturl()}")
        return r.read(2000000)

def verify():
    article_paths = sorted(p.as_posix() for p in Path("articles").glob("*.html"))
    expected = {BASE + p for p in article_paths}
    page = get("")
    if "ヲタクのアキバ！".encode() not in page or b'id="original-articles"' not in page:
        raise RuntimeError("Expected site markers missing")
    if b'property="og:title"' not in page or b'property="og:image"' not in page:
        raise RuntimeError("Homepage social preview metadata missing")
    if not get("assets/v091-hero.jpg").startswith(b"\xff\xd8"):
        raise RuntimeError("Social preview image missing or invalid")
    print("SOCIAL_PREVIEW_OK homepage metadata and image", flush=True)
    missing = expected - Page(page).links
    if missing:
        raise RuntimeError(f"Article links missing from public index: {sorted(missing)}")
    for path in article_paths:
        body = get(path)
        if body != Path(path).read_bytes():
            raise RuntimeError(f"Public article differs from checked-out article: {path}")
        print(f"ARTICLE_OK {BASE+path} sha256={hashlib.sha256(body).hexdigest()}", flush=True)
    en_path = "en/index.html"
    en_url = BASE + en_path
    en_body = get(en_path)
    if en_body != Path(en_path).read_bytes() or b'<html lang="en">' not in en_body:
        raise RuntimeError("Public English guide differs from checked-out guide")
    if en_url not in Page(page).links:
        raise RuntimeError("English guide link missing from public homepage")
    print(f"ENGLISH_OK {en_url} sha256={hashlib.sha256(en_body).hexdigest()}", flush=True)
    root = ET.fromstring(get("sitemap.xml"))
    locations = {el.text for el in root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
    if not expected | {BASE, en_url} <= locations:
        raise RuntimeError(f"Sitemap is missing {sorted((expected | {BASE, en_url}) - locations)}")
    print(f"PUBLIC_CHECK_OK {datetime.now(timezone.utc).isoformat()} {BASE} articles={len(article_paths)} sitemap=ok", flush=True)

for i in range(5):
    try:
        verify()
        break
    except Exception as e:
        print(f"PUBLIC_CHECK_RETRY {i+1}/5: {e}", flush=True)
        if i == 4:
            raise
        time.sleep(30)
