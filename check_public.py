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
    manga_paths = sorted(p.as_posix() for p in Path("manga").rglob("*.html"))
    manga_urls = {BASE + p for p in manga_paths}
    manga_home = BASE + "manga/index.html"
    if manga_paths and manga_home not in Page(page).links:
        raise RuntimeError("Manga index link missing from public homepage")
    for path in manga_paths:
        body = get(path)
        if body != Path(path).read_bytes():
            raise RuntimeError(f"Public manga page differs from checked-out page: {path}")
        print(f"MANGA_OK {BASE+path}", flush=True)
    assets = sorted(p for p in Path("manga").rglob("*") if p.is_file() and p.suffix in {".webp", ".css", ".js"})
    for path in assets:
        if get(path.as_posix()) != path.read_bytes():
            raise RuntimeError(f"Public manga asset differs from checked-out asset: {path}")
    print(f"MANGA_ASSETS_OK count={len(assets)}", flush=True)
    analytics_tag = b'<script src="/akiba/assets/analytics.js" defer></script>'
    for path in ["", en_path, *article_paths, *manga_paths]:
        if analytics_tag not in get(path):
            raise RuntimeError(f"Analytics script missing from public page: {path or 'index.html'}")
    if get("assets/analytics.js") != Path("assets/analytics.js").read_bytes():
        raise RuntimeError("Public analytics script differs from checked-out script")
    print(f"ANALYTICS_TAG_OK pages={2 + len(article_paths) + len(manga_paths)} (delivery only; no analytics test events)", flush=True)
    root = ET.fromstring(get("sitemap.xml"))
    locations = {el.text for el in root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
    if not expected | {BASE, en_url} | manga_urls <= locations:
        raise RuntimeError(f"Sitemap is missing {sorted((expected | {BASE, en_url} | manga_urls) - locations)}")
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
