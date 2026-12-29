"""Ship the role x city pages PR 38 held back (FINISH_HELD_ROLE_PAGES_v1).

Gus 11-29: "finish the held role and city pages in PR 38", then chose:
- Ship the 50 core-role city pages. Each kept its own written copy, but its
  candidate cards were a copy of the metro Atlanta search, so the static cards,
  the "These cards are the metro Atlanta search" note and the "What the public
  search shows" stats section come out. The page's live search
  (js/controller-search.js) fills the grid. Like every role page, it searches
  the whole 100X network on load (its ZIP starts empty), and visitors narrow it
  with the Location filter.
- Leave the audit manager and financial reporting analyst pages out
  (scripts/held_roles.py).

PR 38's branch is far behind main, so it is not merged. This script reads the
held pages from that branch, gives them main's current menu and footer, and
restores the links the hold commit (15b60d6) took out of the live pages.

    python scripts/finish_held_role_pages.py

Safe to re-run: it rewrites the 50 pages and only adds links and entries that
are missing.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from held_roles import is_held_slug, scrub_html  # noqa: E402
from held_rewrites import REWRITES  # noqa: E402
import role_city_facts as facts  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.stafffinancial.com"
BRANCH = "origin/cursor/role-city-filler-holdback-1323"
# The live pages' link lists before the hold commit took the held pages out.
BEFORE_HOLD = "15b60d6^"
CHROME_FROM = ROOT / "tax-manager-recruiters-atlanta.html"
EMPTY_SIG = "4f53cda18c2baa0c"  # card_signature([]) in build_role_city.py

ROLES = [
    "staff-accountant", "senior-accountant", "accounting-manager", "bookkeeper", "payroll",
    "controller", "cfo", "tax-manager", "financial-analyst",
]
CITIES = ["atlanta", "alpharetta", "marietta", "sandy-springs", "buckhead", "johns-creek", "remote"]


def git_show(path: str, ref: str = BRANCH) -> str | None:
    res = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True)
    if res.returncode != 0:
        return None
    return res.stdout.decode("utf-8").replace("\r\n", "\n")


def read(path: Path):
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def write(path: Path, text: str, nl: str = "\n") -> None:
    path.write_bytes(text.replace("\n", nl).encode("utf-8"))


def block(text: str, start: str, end: str) -> str:
    i = text.index(start)
    return text[i : text.index(end, i) + len(end)]


def to_ship():
    """The held pages that ship: every core role x city page not already live."""
    out = []
    for role in ROLES:
        for city in CITIES:
            slug = f"{role}-recruiters-{city}"
            if not (ROOT / f"{slug}.html").exists() or "FINISH_HELD_ROLE_PAGES_v1" in (ROOT / f"{slug}.html").read_text(encoding="utf-8"):
                out.append(slug)
    return out


def finish_page(slug: str, nav: str, footer: str) -> str:
    text = git_show(f"{slug}.html")
    if text is None:
        raise SystemExit(f"{slug}.html is not on {BRANCH}")
    # The hold commit took this redirect script off the live role pages; match them.
    text = re.sub(r"  <script>/\* Clean canonical path\..*?</script>\n", "", text, flags=re.S)
    text = text.replace("<head>\n", "<head>\n  <!-- FINISH_HELD_ROLE_PAGES_v1: shipped from PR 38 by scripts/finish_held_role_pages.py. -->\n", 1)
    text = text.replace(block(text, '<nav class="navbar"', "</nav>"), nav, 1)
    text = text.replace(block(text, "<footer>", "</footer>"), footer, 1)
    # Copied metro cards out; the live search fills the grid on load.
    text = re.sub(r'\s*<article class="talent-card".*?</article>', "", text, flags=re.S)
    text = text.replace('<div id="talent-grid" class="talent-grid">', '<div id="talent-grid" class="talent-grid" hidden>', 1)
    text = re.sub(r'\s*<p class="ctrl-note">[^<]*(?:metro Atlanta search|wider metro)[^<]*</p>', "", text)
    text = re.sub(r"<!-- WIDGET:[0-9a-f]* -->", f"<!-- WIDGET:{EMPTY_SIG} -->", text, count=1)
    # The stats section described the metro pool, not this city.
    text = re.sub(r"<h2>What the public search shows</h2>.*?(?=<h2>)", "", text, count=1, flags=re.S)
    # The opening line pointed at those counts; point it at the live search instead
    # (role_city_facts.lead_line says the same for live_only pages).
    text = text.replace(
        "Profile counts below are from the public search, and names stay off the page.",
        "The search below shows live candidate previews, and names stay off the page.",
    )
    for old, new in REWRITES.items():
        text = text.replace(old, new)
    text = essay_faqs(text, slug)
    return scrub_html(text)


def essay_faqs(text: str, slug: str) -> str:
    """Swap stat-count FAQs for the written ones in scripts/essays, where they exist."""
    role, city = slug.split("-recruiters-")
    faqs = facts._essay_faqs(role, city) or []
    if len(faqs) < 4:
        return text
    faqs = faqs[:6]
    current = [html.unescape(q) for q in re.findall(r'<details class="faq-item"><summary><h3>(.*?)</h3>', text)]
    if current == [q for q, _a in faqs]:
        return text
    shown = "\n".join(
        f'<details class="faq-item"><summary><h3>{html.escape(q)}</h3></summary><p>{html.escape(a)}</p></details>'
        for q, a in faqs
    )
    text, n = re.subn(
        r'(<h2>Common questions</h2>\n)(?:<details class="faq-item">.*?</details>\n?)+',
        lambda m: m.group(1) + shown + "\n",
        text,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit(f"{slug}: FAQ block not found")

    def schema(match):
        data = json.loads(match.group(1))
        for node in data.get("@graph", [data]):
            if node.get("@type") == "FAQPage":
                node["mainEntity"] = [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ]
        return '<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n  </script>"

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', schema, text, count=1, flags=re.S)


def restore_blocks(path: Path, pattern: str) -> int:
    """Put back the branch version of each matching block, minus held-role links."""
    rel = path.relative_to(ROOT).as_posix()
    branch = git_show(rel, BEFORE_HOLD)
    if branch is None:
        return 0
    text, nl = read(path)
    ours = re.findall(pattern, text, flags=re.S)
    theirs = [scrub_html(b) for b in re.findall(pattern, branch, flags=re.S)]
    if len(ours) != len(theirs):
        print(f"skip {rel}: {len(ours)} blocks here, {len(theirs)} on the branch")
        return 0
    n = 0
    for old, new in zip(ours, theirs):
        if old != new:
            text = text.replace(old, new, 1)
            n += 1
    if n:
        write(path, text, nl)
    return n


def link_ok(href: str) -> bool:
    p = href.lstrip("/")
    return (ROOT / p).is_file() or (ROOT / f"{p}.html").is_file() or (ROOT / p / "index.html").is_file()


def patch_sitemap(slugs):
    path = ROOT / "sitemap.xml"
    text, nl = read(path)
    today = date.today().isoformat()
    added = 0
    for slug in slugs:
        loc = f"<loc>{SITE}/{slug}</loc>"
        if loc in text:
            continue
        text = text.replace("</urlset>", f"  <url>\n    {loc}\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>", 1)
        added += 1
    write(path, text, nl)
    return added


def patch_llms(slugs):
    path = ROOT / "llms.txt"
    text, nl = read(path)
    names = {}
    for line in re.findall(r"^- \[([^\]]+) recruiters\]\(" + re.escape(SITE) + r"/([a-z-]+)-recruiters\)$", text, flags=re.M):
        names[line[1]] = line[0]
    added = 0
    for slug in slugs:
        if f"({SITE}/{slug})" in text:
            continue
        role, city = slug.split("-recruiters-")
        place = "remote roles" if city == "remote" else city.replace("-", " ").title()
        line = f"- [{names.get(role, role.replace('-', ' ').title())} recruiters in {place}]({SITE}/{slug})\n"
        # After the last line for the same role, so the list stays grouped.
        last = list(re.finditer(r"^- \[[^\]]*\]\(" + re.escape(SITE) + "/" + role + r"-recruiters[^)]*\)\n", text, flags=re.M))
        i = last[-1].end() if last else len(text)
        text = text[:i] + line + text[i:]
        added += 1
    write(path, text, nl)
    return added


def main():
    chrome, _ = read(CHROME_FROM)
    nav = block(chrome, '<nav class="navbar"', "</nav>")
    footer = block(chrome, "<footer>", "</footer>")
    slugs = to_ship()
    for slug in slugs:
        write(ROOT / f"{slug}.html", finish_page(slug, nav, footer))
    print("pages written:", len(slugs))
    restored = 0
    targets = [p for p in ROOT.glob("*-recruiters*.html") if not is_held_slug(p.stem) and p.stem not in slugs]
    targets += [ROOT / "finance-recruiters.html"] + list((ROOT / "accounting-recruiters").glob("*.html"))
    for path in targets:
        restored += restore_blocks(path, r'<ul class="role-links">.*?</ul>')
        restored += restore_blocks(path, r'<p class="ctrl-hint">.*?</p>')
        restored += restore_blocks(path, r"<!-- role-city-links -->.*?</ul>")
    print("link blocks restored on live pages:", restored)
    print("sitemap entries added:", patch_sitemap(slugs))
    print("llms.txt lines added:", patch_llms(slugs))
    bad = sorted(
        {(p.name, h) for p in [ROOT / f"{s}.html" for s in slugs] + targets
         for h in re.findall(r'href="(/[a-z0-9-]+(?:/[a-z0-9-]*)?)"', p.read_text(encoding="utf-8")) if not link_ok(h)}
    )
    print("broken internal links:", bad[:20] or "none")


if __name__ == "__main__":
    main()

# SHORT_TITLES_v1: keep the titles this build writes short enough for Google
if __name__ == "__main__":
    import pathlib, subprocess, sys
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("short_titles.py")), str(pathlib.Path(__file__).resolve().parents[1])], check=True)
