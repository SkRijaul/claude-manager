"""Read pages and crawl public websites, printing little and saving the rest.

  crawl.py read URL [URL ...] [--full]          main text of each page
  crawl.py map  URL [--match REGEX]             page addresses from the sitemap
  crawl.py feed URL                             newest links from the site's RSS/Atom feed
  crawl.py site URL [--pages 50] [--depth 3] [--match REGEX] [--out DIR]
                                                save a site's pages as Markdown plus index.tsv

Needs: pip install trafilatura scrapy. Uses Obscura, if present, for pages that need JavaScript.
robots.txt is obeyed. No logins, CAPTCHAs or bot protection are bypassed.
"""
import argparse
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urldefrag, urlparse
from urllib.robotparser import RobotFileParser

warnings.filterwarnings("ignore", message="SOCKS support")
import trafilatura  # noqa: E402

AGENT = "Mozilla/5.0 (compatible; personal-reader/1.0)"
PREVIEW = 3000
THIN = 250


def web_url(value):
    value = value if "://" in value else "https://" + value
    parts = urlparse(value)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise argparse.ArgumentTypeError(f"not a web address: {value}")
    return value


def get(url):
    from urllib.request import Request, urlopen
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=25) as r:
        return r.read(8_000_000), r.headers.get_content_type()


_robots = {}


def allowed(url):
    p = urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    if root not in _robots:
        rules = RobotFileParser()
        try:
            rules.parse(get(root + "/robots.txt")[0].decode("utf-8", "replace").splitlines())
        except Exception as e:
            code = getattr(e, "code", 0)
            # No robots.txt means no limits; a refusal or server fault means stay out.
            rules.parse(["User-agent: *", "Disallow: /"] if code in (401, 403) or code >= 500 else [])
        _robots[root] = rules
    return _robots[root].can_fetch(AGENT, url)


def to_markdown(source, url):
    return trafilatura.extract(source, url=url, output_format="markdown", include_links=False,
                               include_tables=True, favor_recall=True) or ""


def obscura(url):
    exe = os.environ.get("OBSCURA") or shutil.which("obscura")
    if not exe:
        for up in Path(__file__).resolve().parents:
            if (up / "tools/obscura/obscura.exe").is_file():
                exe = str(up / "tools/obscura/obscura.exe")
                break
    if not exe:
        return ""
    try:
        r = subprocess.run([exe, "fetch", url, "--dump", "html"], capture_output=True, timeout=45)
        return to_markdown(r.stdout.decode("utf-8", "replace"), url)
    except (OSError, subprocess.TimeoutExpired):
        return ""


def read_one(url, full):
    """(worked, printable result) for one address."""
    if not allowed(url):
        return False, f"# {url}\n[skipped: robots.txt does not allow it]\n"
    how, text, why = "direct", "", ""
    try:
        body, kind = get(url)
        if "html" in kind or "xml" in kind:
            text = to_markdown(body, url)
        elif kind.startswith("text/") or kind == "application/json":
            text = body.decode("utf-8", "replace")
        else:
            why = f"{kind} file, not a page"
    except Exception as e:
        why = str(e)
    # Only a page that loaded but looks empty needs JavaScript. A refusal is respected.
    if not why and len(text) < THIN:
        rendered = obscura(url)
        if len(rendered) > len(text):
            how, text = "with JavaScript", rendered
    if not text:
        return False, f"# {url}\n[no text: {why or 'nothing readable found'}]\n"
    cut = text if full else text[:PREVIEW]
    more = f"\n[{len(text) - len(cut)} more characters, use --full]" if len(cut) < len(text) else ""
    return True, f"# {url} ({how}, {len(text)} characters)\n{cut}{more}\n"


def read(a):
    worked = 0
    with ThreadPoolExecutor(3) as pool:
        for ok, result in pool.map(lambda u: read_one(u, a.full), a.urls):
            worked += ok
            print(result, flush=True)
    return 0 if worked else 1


def listing(urls, match, empty):
    urls = [u for u in dict.fromkeys(urls) if not match or re.search(match, u)]
    print("\n".join(urls[:200]) or empty)
    if len(urls) > 200:
        print(f"[{len(urls) - 200} more, narrow it with --match]")
    return 0 if urls else 1


def site_map(a):
    from trafilatura.sitemaps import sitemap_search
    urls = sitemap_search(a.url, max_sitemaps=20)
    if not urls:  # trafilatura gives up on some sites, so look in the usual place
        p = urlparse(a.url)
        try:
            body = get(f"{p.scheme}://{p.netloc}/sitemap.xml")[0].decode("utf-8", "replace")
            urls = [html.unescape(u) for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", body)]
        except Exception as e:
            print(f"[sitemap.xml: {e}]")
    return listing(urls, a.match, "No address matches --match." if urls else "No sitemap found. Try: site")


def feed(a):
    from trafilatura.feeds import find_feed_urls
    return listing(find_feed_urls(a.url), None, "No feed found.")


def site(a):
    import scrapy
    from scrapy.crawler import CrawlerProcess
    from scrapy.linkextractors import LinkExtractor

    host = urlparse(a.url).hostname
    out = Path(a.out or f"crawl-{host}-{time.strftime('%Y%m%d-%H%M%S')}").resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty. Choose another folder with --out.")
    out.mkdir(parents=True, exist_ok=True)
    rows, seen, texts = [], set(), set()

    class Pages(scrapy.Spider):
        name = "pages"
        start_urls = [a.url]
        allowed_domains = [host.removeprefix("www.")]
        links = LinkExtractor(allow_domains=allowed_domains)

        def parse(self, response):
            if not isinstance(response, scrapy.http.HtmlResponse) or len(rows) >= a.pages:
                return
            url = urldefrag(response.url)[0]
            if url not in seen and (not a.match or re.search(a.match, url)):
                seen.add(url)
                text = to_markdown(response.text, url)
                if text and text not in texts:
                    texts.add(text)
                    slug = re.sub(r"[^A-Za-z0-9]+", "-", urlparse(url).path).strip("-")[:60] or "home"
                    name = f"{slug}-{hashlib.sha1(url.encode()).hexdigest()[:6]}.md"
                    (out / name).write_text(f"Source: {url}\n\n{text}\n", encoding="utf-8")
                    title = " ".join((response.css("title::text").get() or "").split())
                    rows.append((name, str(len(text)), title, url))
            for link in self.links.extract_links(response):
                yield response.follow(link, self.parse)

    process = CrawlerProcess({
        "USER_AGENT": AGENT, "ROBOTSTXT_OBEY": True, "LOG_LEVEL": "CRITICAL", "TELNETCONSOLE_ENABLED": False,
        "DEPTH_LIMIT": a.depth, "DOWNLOAD_DELAY": 0.5, "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
        "AUTOTHROTTLE_ENABLED": True, "AUTOTHROTTLE_START_DELAY": 1, "AUTOTHROTTLE_MAX_DELAY": 15, "DOWNLOAD_TIMEOUT": 25, "RETRY_TIMES": 1, "DOWNLOAD_MAXSIZE": 8_000_000,
        "CLOSESPIDER_PAGECOUNT": a.pages * 4, "CLOSESPIDER_TIMEOUT": a.minutes * 60, "MEMUSAGE_ENABLED": False,
        # Breadth first, so a small page limit gets the main pages.
        "DEPTH_PRIORITY": 1, "SCHEDULER_DISK_QUEUE": "scrapy.squeues.PickleFifoDiskQueue",
        "SCHEDULER_MEMORY_QUEUE": "scrapy.squeues.FifoMemoryQueue",
        "EXTENSIONS": {},
    })
    crawler = process.create_crawler(Pages)
    from scrapy import signals

    def stop_when_full(response, request, spider):
        if len(rows) >= a.pages:
            crawler.engine.close_spider(spider, "enough pages")
    crawler.signals.connect(stop_when_full, signal=signals.response_received)
    process.crawl(crawler)
    process.start()
    (out / "index.tsv").write_text("file\tcharacters\ttitle\turl\n" + "".join("\t".join(r) + "\n" for r in rows),
                                   encoding="utf-8")
    print(f"{len(rows)} pages saved in {out}\nStart with index.tsv, then grep the folder.")
    if not rows:
        print(f"Reason: {crawler.stats.get_value('finish_reason')}. robots.txt may forbid it, or the site needs JavaScript (try read).")
    return 0 if rows else 1


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    c = s.add_parser("read"); c.add_argument("urls", nargs="+", type=web_url); c.add_argument("--full", action="store_true"); c.set_defaults(run=read)
    c = s.add_parser("map"); c.add_argument("url", type=web_url); c.add_argument("--match"); c.set_defaults(run=site_map)
    c = s.add_parser("feed"); c.add_argument("url", type=web_url); c.set_defaults(run=feed)
    c = s.add_parser("site"); c.add_argument("url", type=web_url); c.add_argument("--match"); c.add_argument("--out")
    c.add_argument("--pages", type=int, default=50); c.add_argument("--depth", type=int, default=3)
    c.add_argument("--minutes", type=int, default=10); c.set_defaults(run=site)
    a = p.parse_args()
    return a.run(a)


if __name__ == "__main__":
    sys.exit(main())
