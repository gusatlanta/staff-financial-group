#!/usr/bin/env python3
"""Check stafffinancial.com before a merge (SITE_CHECK_v1, 2026-11-30; adapted from LawStaff's tools/check_site.py).

    python scripts/check_site.py

Every .html page:
  1. every internal href/src resolves to a file (extensionless URLs map to .html, folders to
     index.html), and every #fragment to an id on the target page
  2. every <script type="application/ld+json"> block parses as JSON
  3. exactly one <h1> (noindex forwarding pages are skipped)
  4. sitemap.xml lists only pages that exist, and every page that is indexable and whose
     canonical points at itself is in sitemap.xml
Position hubs (build_role_city.py --positions), the blocks build_positions.py writes and the hiring-rules panels
(POSITIONS_WE_PLACE_v1, HIRING_RULES_v1):
  5. meta description 120 to 158 characters
  6. copy has no em or en dashes and no raw "&" (the term FP&A is allowed)
  7. each position page is linked from the home page, finance-recruiters.html and llms.txt

Exits 0 when everything passes, 1 otherwise.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
SITE = "https://www.stafffinancial.com"
SKIP = {".git", ".claude", "node_modules", "scripts"}
# Indexable pages left out of sitemap.xml on purpose: the partner page came out with the Hiring Club
# menu change (commit c8c1768), and the hire-talent results page is a search page.
NOT_IN_SITEMAP = {"partners.html", "hire-talent/results/index.html"}


def pages() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.html") if not SKIP & set(p.relative_to(ROOT).parts))


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def resolve(base: Path, url: str) -> Path | None:
    """Map an internal URL to the file the static host serves, or None if there is none."""
    path = unquote(urlsplit(url).path)
    if path.startswith("/"):
        target = ROOT / path.lstrip("/")
    else:
        target = (base.parent / path) if path else base
    target = Path(str(target))
    candidates = [target] if path else [base]
    if str(path).endswith("/") or target.is_dir():
        candidates = [target / "index.html"]
    elif not target.suffix:
        candidates = [target.with_name(target.name + ".html"), target / "index.html"]
    for c in candidates:
        try:
            c = c.resolve()
        except OSError:
            continue
        if c.is_file():
            return c
    return None


def visible_copy(text: str) -> str:
    """Page copy between the menu and the footer, without tags, scripts or styles."""
    start = text.find("</nav>")
    end = text.find("<footer")
    body = text[start if start >= 0 else 0: end if end >= 0 else len(text)]
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    body = re.sub(r"<form\b.*?</form>", " ", body, flags=re.S)
    return re.sub(r"<[^>]+>", " ", body)


def main() -> int:
    problems: list[str] = []
    texts = {p: p.read_text(encoding="utf-8") for p in pages()}
    ids = {p.resolve(): set(re.findall(r'\bid="([^"]+)"', t)) | set(re.findall(r'\bname="([^"]+)"', t)) for p, t in texts.items()}

    # 1. internal links (links built inside scripts are skipped)
    for p, text in texts.items():
        markup = re.sub(r"<script\b.*?</script>", " ", text, flags=re.S)
        for attr, url in re.findall(r'\b(href|src)="([^"]*)"', markup):
            url = html.unescape(url)
            if not url or url.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "//", "{")):
                continue
            target = resolve(p, url)
            if target is None:
                problems.append(f"{rel(p)}: broken {attr} {url}")
                continue
            frag = urlsplit(url).fragment
            if frag and target.suffix == ".html" and frag not in ids.get(target, set()):
                problems.append(f"{rel(p)}: missing #{frag} on {target.relative_to(ROOT).as_posix()}")

    # 2. structured data, 3. one h1
    for p, text in texts.items():
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                problems.append(f"{rel(p)}: JSON-LD does not parse ({exc})")
        noindex = re.search(r'<meta name="robots" content="[^"]*noindex', text)
        h1 = len(re.findall(r"<h1\b", text))
        if h1 != 1 and not noindex:
            problems.append(f"{rel(p)}: {h1} h1 tags")

    # 4. sitemap
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    for loc in locs:
        if resolve(ROOT / "index.html", loc.replace(SITE, "") or "/") is None:
            problems.append(f"sitemap.xml: {loc} has no page")
    listed = set(locs)
    for p, text in texts.items():
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', text)
        if not canon or re.search(r'<meta name="robots" content="[^"]*noindex', text):
            continue
        target = resolve(ROOT / "index.html", canon.group(1).replace(SITE, "") or "/")
        if target == p.resolve() and canon.group(1) not in listed and rel(p) not in NOT_IN_SITEMAP:
            problems.append(f"sitemap.xml: missing {canon.group(1)}")

    # 5-7. new pages and blocks
    from build_positions import shipping_roles
    from state_hiring_rules import NOTE, RULES
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    hub = (ROOT / "finance-recruiters.html").read_text(encoding="utf-8")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    checked = []
    for role in shipping_roles():
        name = f"{role['slug']}-recruiters.html"
        text = (ROOT / name).read_text(encoding="utf-8")
        checked.append((name, visible_copy(text)))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', text).group(1))
        if not 120 <= len(desc) <= 158:
            problems.append(f"{name}: meta description is {len(desc)} characters")
        href = f'href="/{role["slug"]}-recruiters"'
        for where, body in (("index.html", home), ("finance-recruiters.html", hub)):
            if href not in body:
                problems.append(f"{name}: not linked from {where}")
        if f"{SITE}/{role['slug']}-recruiters)" not in llms:
            problems.append(f"{name}: not in llms.txt")
    for slug, lines in RULES.items():
        checked.append((f"rules {slug}", " ".join(lines + [NOTE])))
    grid = home[home.find("POSITIONS:START"): home.find("POSITIONS:END")]
    checked.append(("home grid", re.sub(r"<[^>]+>", " ", grid)))
    for name, copy in checked:
        copy = html.unescape(copy).replace("FP&A", "FPA")
        for ch, label in (("—", "em dash"), ("–", "en dash"), ("&", 'raw "&"')):
            if ch in copy:
                problems.append(f"{name}: {label} in copy")

    for line in problems:
        print(line)
    print(f"{len(texts)} pages, {len(locs)} sitemap URLs, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
