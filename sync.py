#!/usr/bin/env python3
"""Copy Medium posts into content/posts and their images into docs/img/posts.

    python3 sync.py            add posts that are not here yet
    python3 sync.py --refresh  re-download every post in the feed (keeps summaries)

Medium's feed only lists the ten latest posts. Posts already copied stay here.
"""
import html, io, json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

FEED = "https://medium.com/feed/@devjoel880"
ROOT = Path(__file__).parent
POSTS = ROOT / "content/posts"
IMAGES = ROOT / "docs/img/posts"
KEEP = {"p", "strong", "em", "b", "i", "ul", "ol", "li", "blockquote", "figure",
        "figcaption", "code", "h2", "h3", "h4", "a", "pre"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


class Cleaner(HTMLParser):
    """Rebuild post HTML from an allow-list, so no scripts or trackers come along."""

    def __init__(self):
        super().__init__()
        self.out, self.pre = [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "br":
            self.out.append("\n" if self.pre else "<br>")
        elif tag == "img":
            if a.get("width") != "1" and "/_/stat" not in (a.get("src") or ""):
                self.out.append(image(a["src"], a.get("alt") or ""))
        elif tag == "a":
            href = a.get("href") or ""
            ok = urlparse(href).scheme in ("http", "https", "mailto")
            self.out.append(f'<a href="{html.escape(href)}">' if ok else "<a>")
        elif tag in KEEP:
            self.pre = self.pre or tag == "pre"
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in KEEP:
            if tag == "pre":
                self.pre = False
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))


def image(src, alt):
    name = re.sub(r"[^A-Za-z0-9_-]", "", Path(urlparse(src).path).stem) + ".webp"
    path = IMAGES / name
    if not path.exists():
        im = Image.open(io.BytesIO(get(src)))
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
        im.thumbnail((1600, 2400))
        im.save(path, quality=84)
    w, h = Image.open(path).size
    return (f'<img src="../img/posts/{name}" alt="{html.escape(alt)}" '
            f'width="{w}" height="{h}" loading="lazy">')


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def tidy(body, title):
    """Medium flattens headings. Put the hierarchy back and fill in alt text."""
    first = re.match(r"\s*<h3>(.*?)</h3>", body, re.S)
    if first and text(first[1]).startswith(title.rstrip("…").strip()):
        title, body = text(first[1]), body[first.end():]
    body = re.sub(r"<p><strong>(Part \d+:.*?)</strong></p>", r"<h3>\1</h3>", body)
    body = re.sub(r"<(/?)h4>", r"<\1h3>", body)
    parts = re.search(r"<h3>(<strong>)?Part \d", body)

    def heading(m):
        t = text(m[1])
        top = not parts or re.match(r"(Part \d|Conclusion|Engineering Reflections|The Attack Lifecycle)", t)
        level = 2 if top else 3
        return f"<h{level}>{html.escape(t, quote=False)}</h{level}>"

    body = re.sub(r"<h3>(.*?)</h3>", heading, body, flags=re.S)

    def figure(m):
        cap = re.search(r"<figcaption>(.*?)</figcaption>", m[0], re.S)
        alt = text(cap[1]) if cap else f"Screenshot from the write-up “{title}”"
        return m[0].replace('alt=""', f'alt="{html.escape(alt)}"')

    return title, re.sub(r"<figure>.*?</figure>", figure, body, flags=re.S)


def main():
    refresh = "--refresh" in sys.argv
    for d in (POSTS, IMAGES):
        d.mkdir(parents=True, exist_ok=True)
    ns = "{http://purl.org/rss/1.0/modules/content/}encoded"
    for item in ET.fromstring(get(FEED)).find("channel").findall("item"):
        url = item.findtext("link").split("?")[0]
        slug = re.sub(r"-[0-9a-f]{10,12}$", "", url.rsplit("/", 1)[1])
        path = POSTS / f"{slug}.html"
        if path.exists() and not refresh:
            continue
        c = Cleaner()
        c.feed(item.findtext(ns) or "")
        c.close()
        title, body = tidy("".join(c.out), item.findtext("title"))
        intro = re.search(r"<p>(.*?)</p>", body, re.S)
        summary = text(intro[1]) if intro else ""
        if path.exists():
            summary = json.loads(path.read_text().split("\n", 1)[0])["summary"]
        meta = {"title": title, "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat(),
                "url": url, "tags": [t.text for t in item.findall("category")], "summary": summary}
        path.write_text(json.dumps(meta, ensure_ascii=False) + "\n" + body + "\n")
        print("copied", slug)


if __name__ == "__main__":
    main()
