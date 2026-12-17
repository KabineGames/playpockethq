#!/usr/bin/env python3
"""
IndexNow ping for playpockethq.com (stdlib only). Run after build_site.py, once the site is live.

Only pages listed in sitemap.xml are sent, and by default only the ones whose built file
changed in git since REF. IndexNow feeds Bing (and through it ChatGPT/Copilot search), Yandex and others.

  python3 indexnow_ping.py --since HEAD~1          # pages changed by the last commit
  python3 indexnow_ping.py --since <sha> --dry-run # show payload, send nothing
  python3 indexnow_ping.py --all                   # every sitemap URL
  python3 indexnow_ping.py --urls https://playpockethq.com/how-we-test.html
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOMAIN = "https://playpockethq.com"
HOST = "playpockethq.com"
ENDPOINT = "https://api.indexnow.org/indexnow"


def find_key() -> tuple[str, str]:
    """The key file is <key>.txt in the site root, containing the key itself."""
    for f in ROOT.glob("*.txt"):
        if re.fullmatch(r"[0-9a-f]{32}", f.stem) and f.read_text(encoding="utf-8").strip() == f.stem:
            return f.stem, f"{DOMAIN}/{f.name}"
    sys.exit("IndexNow key file (<32-hex>.txt containing its own name) not found in site root.")


def sitemap_urls() -> list[str]:
    return re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))


def url_to_path(url: str) -> str:
    return url.removeprefix(DOMAIN).lstrip("/") or "index.html"


def changed_since(ref: str) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", ref, "HEAD"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    changed = set(out.split())
    return [u for u in sitemap_urls() if url_to_path(u) in changed]


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--since", metavar="REF", help="send sitemap pages changed between REF and HEAD")
    g.add_argument("--all", action="store_true", help="send every sitemap URL")
    g.add_argument("--urls", nargs="+", help="send exactly these URLs")
    ap.add_argument("--dry-run", action="store_true", help="print payload, send nothing")
    a = ap.parse_args()

    urls = a.urls or (sitemap_urls() if a.all else changed_since(a.since))
    bad = [u for u in urls if not u.startswith(DOMAIN + "/")]
    if bad:
        sys.exit(f"URLs outside {DOMAIN}: {bad}")
    if not urls:
        print("No sitemap page changed; nothing to send.")
        return

    key, key_loc = find_key()
    payload = {"host": HOST, "key": key, "keyLocation": key_loc, "urlList": urls}
    print(json.dumps(payload, indent=2))
    if a.dry_run:
        print(f"[dry-run] nothing sent ({len(urls)} URLs)")
        return

    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    print(f"IndexNow response: HTTP {code} ({len(urls)} URLs)")
    if code not in (200, 202):
        sys.exit(1)


if __name__ == "__main__":
    main()
