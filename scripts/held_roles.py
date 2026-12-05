"""Roles whose pages stay off the site, and link cleanup for them (HELD_ROLES_v1).

Gus 11-29, finishing PR 38: the audit manager and financial reporting analyst
pages stay out. The public 100X search has 1 to 5 matching profiles for these
roles (one "audit manager" is a hotel night auditor). Add them back here when
the pool grows.

build_role_city.py still writes 89 pages. After a --full run it calls
scrub_held_roles(), which deletes these pages and removes every link, sitemap
entry and llms.txt line that points at them.
"""

from __future__ import annotations

import re
from pathlib import Path

HELD_ROLES = ("audit-manager", "financial-reporting-analyst", "accounts-payable", "accounts-receivable")
# POSITIONS_WE_PLACE_v1 (Gus 11-30, "Real pools only"): the accounts payable and accounts
# receivable hubs are written (scripts/sf_positions.py, scripts/essays) but held until their
# public candidate pools grow; near Atlanta the AP search returned 2 to 5 profiles.

_HELD = "(?:" + "|".join(re.escape(r) for r in HELD_ROLES) + ")"
_HREF = r'href="/' + _HELD + r'-recruiters(?:-[a-z-]+)?"'


def is_held_slug(slug: str) -> bool:
    return any(slug == f"{r}-recruiters" or slug.startswith(f"{r}-recruiters-") for r in HELD_ROLES)


def scrub_html(text: str) -> str:
    """Remove links to held role pages from one page's HTML."""
    # List items that link a held page.
    text = re.sub(r"<li>(?:(?!</li>).)*?" + _HREF + r"(?:(?!</li>).)*?</li>\s*", "", text, flags=re.S)
    # "Try:" hints: drop the separator and the link together.
    text = re.sub(r"\s*·\s*<a " + _HREF + r">[^<]*</a>", "", text)
    text = re.sub(r"<a " + _HREF + r">[^<]*</a>\s*·\s*", "", text)
    # Menu entries such as "Internal Audit & Compliance".
    text = re.sub(r"[ \t]*<a " + _HREF + r"[^>]*>[^<]*</a>\n", "", text)
    return text


def scrub_sitemap(text: str) -> str:
    return re.sub(
        r"  <url>\s*<loc>https://www\.stafffinancial\.com/" + _HELD + r"-recruiters(?:-[a-z-]+)?</loc>.*?</url>\n",
        "",
        text,
        flags=re.S,
    )


def scrub_llms(text: str) -> str:
    return re.sub(r"^- \[[^\]]*\]\(https://www\.stafffinancial\.com/" + _HELD + r"-recruiters(?:-[a-z-]+)?\)\n", "", text, flags=re.M)


def scrub_held_roles(root: Path) -> None:
    """Delete held role pages and every reference to them under root."""
    for path in root.glob("*-recruiters*.html"):
        if is_held_slug(path.stem):
            path.unlink()
    pages = list(root.glob("*.html")) + list((root / "accounting-recruiters").glob("*.html"))
    for path in pages:
        old = path.read_text(encoding="utf-8")
        new = scrub_html(old)
        if new != old:
            path.write_text(new, encoding="utf-8")
    for name, fn in (("sitemap.xml", scrub_sitemap), ("llms.txt", scrub_llms)):
        path = root / name
        old = path.read_text(encoding="utf-8")
        new = fn(old)
        if new != old:
            path.write_text(new, encoding="utf-8")
