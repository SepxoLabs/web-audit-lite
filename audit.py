#!/usr/bin/env python3
"""Web Audit Lite by Sepxo Labs.

A small, dependency-free homepage check for shop owners and small teams.
It looks at the basics a visitor feels first: can they contact you, tap to
call, read the page on a phone, and understand what you sell?

Usage:
    python3 audit.py https://example.com
    python3 audit.py example.com

For the full 18-point scan with evidence and repair estimates, use the
free tool at https://webmatkhach.sepxolabs.com/
"""

import http.client
import re
import sys
import time
import urllib.request
import urllib.error
from html.parser import HTMLParser
from urllib.parse import urlparse

USER_AGENT = "WebAuditLite/1.0 (+https://webmatkhach.sepxolabs.com/)"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.meta = {}
        self.links = []
        self.lang = ""
        self.has_favicon = False
        self._link_text = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            if "icon" in rel:
                self.has_favicon = True
        elif tag == "a":
            self._link_text = [a.get("href", ""), ""]

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._link_text is not None:
            self._link_text[1] += data

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._link_text is not None:
            self.links.append((self._link_text[0], self._link_text[1].strip()))
            self._link_text = None


def fetch(url):
    best = None
    elapsed = 0.0
    for attempt in range(3):
        start = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=20) as resp:
            try:
                body = resp.read(2_000_000)
            except http.client.IncompleteRead as exc:
                body = exc.partial or b""
            result = (resp.geturl(), resp.status, body)
        if attempt == 0:
            elapsed = time.time() - start
        if best is None or len(result[2]) > len(best[2]):
            best = result
        if len(best[2]) >= 1000:
            break
    return best[0], best[1], best[2], elapsed


def check(label, ok, detail):
    mark = "PASS" if ok else "CHECK"
    print(f"[{mark}] {label}: {detail}")
    return 1 if ok else 0


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    url = argv[1].strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url

    try:
        final_url, status, body, elapsed = fetch(url)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"Could not load {url}: {exc}")
        return 1

    html = body.decode("utf-8", errors="ignore")
    page = PageParser()
    try:
        page.feed(html)
    except Exception:
        pass

    hrefs = " ".join(h.lower() for h, _ in page.links)
    text = " ".join(t.lower() for _, t in page.links)
    title = page.title.strip()
    description = page.meta.get("description", "").strip()

    print(f"Web Audit Lite - {final_url} (HTTP {status})\n")
    passed = 0
    total = 8
    passed += check("HTTPS", final_url.lower().startswith("https://"),
                    "secure connection" if final_url.lower().startswith("https://")
                    else "visitors see a not-secure warning")
    passed += check("Response time", elapsed < 2.5, f"{elapsed:.2f}s for the homepage")
    passed += check("Title", 10 <= len(title) <= 70,
                    f'"{title[:70]}" ({len(title)} chars)' if title else "missing")
    passed += check("Meta description", 50 <= len(description) <= 170,
                    f"{len(description)} chars" if description else "missing")
    passed += check("Mobile viewport", "viewport" in page.meta,
                    "set" if "viewport" in page.meta else "missing, page may zoom badly on phones")
    contact = [name for name, needle in
               [("tap-to-call", "tel:"), ("email", "mailto:"),
                ("Zalo", "zalo.me"), ("WhatsApp", "wa.me"), ("Messenger", "m.me")]
               if needle in hrefs]
    passed += check("Contact channels", bool(contact),
                    ", ".join(contact) if contact else "no tap-to-call, email, Zalo, WhatsApp or Messenger link found")
    cta_words = ["buy", "order", "book", "contact", "quote", "mua", "dat hang",
                 "dat lich", "lien he", "bao gia", "nhan tin", "goi ngay"]
    plain = re.sub(r"[^a-z0-9 ]", " ", text)
    cta = [w for w in cta_words if w in plain or w in text]
    passed += check("Call to action", bool(cta),
                    "found: " + ", ".join(sorted(set(cta))[:4]) if cta
                    else "no clear buy / book / contact button text found")
    passed += check("Share preview", bool(page.meta.get("og:title") or page.meta.get("og:image")),
                    "Open Graph tags present" if page.meta.get("og:title") or page.meta.get("og:image")
                    else "links shared on Facebook/Zalo may show no image")

    print(f"\n{passed}/{total} basics in place.")
    print("Full free scan (18 checks, evidence, repair estimates): "
          "https://webmatkhach.sepxolabs.com/")
    print("Built by Sepxo Labs - https://sepxolabs.com/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
