#!/usr/bin/env python3
"""Build Staff Financial role x city pages and refresh live candidate cards.

  python3 scripts/build_role_city.py --full --no-ping
      Write all 89 pages, forwarders, sitemap, links, and llms.txt, then remove
      the held roles' 16 pages and their links (scripts/held_roles.py), leaving 73.
      A city page with no candidate pool of its own ships with no static cards and
      no stats section; its live search fills the grid.

  python3 scripts/build_role_city.py --cards
      Rebuild only the candidate cards from the public search API.
      When a page's cards change, bump its sitemap lastmod and the
      visible "Updated Month D, YYYY" line, then ping IndexNow.

The scheduled GitHub Action stays off until Gus says to enable it.
Each commit on the deployed branch auto-deploys the live site.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import role_city_prose as prose
from held_roles import is_held_slug, scrub_held_roles

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.stafffinancial.com"
SEARCH_URL = "https://100xrecruiting.com/api/public/candidate-search"
FILTERS_URL = "https://100xrecruiting.com/api/public/search-filters"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
PHONE = "404-250-0790"
PHONE_LINKS = (
    '<a class="talent-phone" href="tel:+16787775627">678-777-5627</a> or '
    '<a class="talent-phone" href="tel:+14042500790">404-250-0790</a>'
)
FOOTER_PHONES = (
    '<li><a href="tel:+16787775627">678-777-5627</a> or '
    '<a href="tel:+14042500790">404-250-0790</a></li>'
)
PROOF = "Led by a Big 4 CPA who has been placing accounting and finance talent since 1998."
UPDATED_RE = re.compile(
    r'<p class="role-updated" data-updated="[^"]*">Updated [^<]*</p>'
)
WIDGET_RE = re.compile(r"<!-- WIDGET:[0-9a-f]* -->.*?<!-- /WIDGET -->", re.S)
EMDASH = "\u2014"

CITIES = [
    {"slug": "atlanta", "name": "Atlanta", "words": ["Atlanta"], "zip": "30303", "miles": "25"},
    {"slug": "alpharetta", "name": "Alpharetta", "words": ["Alpharetta"], "zip": "30009", "miles": "20"},
    {"slug": "marietta", "name": "Marietta", "words": ["Marietta"], "zip": "30060", "miles": "20"},
    {"slug": "sandy-springs", "name": "Sandy Springs", "words": ["Sandy", "Springs"], "zip": "30328", "miles": "15"},
    {"slug": "buckhead", "name": "Buckhead", "words": ["Buckhead"], "zip": "30305", "miles": "10"},
    {"slug": "johns-creek", "name": "Johns Creek", "words": ["Johns", "Creek"], "zip": "30097", "miles": "15"},
    {"slug": "remote", "name": "Remote", "words": ["Remote"], "zip": "", "miles": "", "remote": True},
]
NEARBY = {
    "atlanta": ["buckhead", "sandy-springs", "marietta", "alpharetta"],
    "alpharetta": ["johns-creek", "sandy-springs", "atlanta", "remote"],
    "marietta": ["atlanta", "sandy-springs", "buckhead", "alpharetta"],
    "sandy-springs": ["atlanta", "buckhead", "alpharetta", "marietta"],
    "buckhead": ["atlanta", "sandy-springs", "marietta", "johns-creek"],
    "johns-creek": ["alpharetta", "atlanta", "sandy-springs", "remote"],
    "remote": ["atlanta", "alpharetta", "buckhead", "sandy-springs"],
}
LOC_PAGE = {
    "atlanta": "/accounting-recruiters/",
    "alpharetta": "/accounting-recruiters/alpharetta-ga.html",
    "marietta": "/accounting-recruiters/marietta-ga.html",
    "sandy-springs": "/accounting-recruiters/sandy-springs-ga.html",
    "buckhead": "/accounting-recruiters/buckhead-ga.html",
    "johns-creek": "/accounting-recruiters/johns-creek-ga.html",
    "remote": "/accounting-recruiters/remote.html",
}
PHASE1_FILE = {
    "alpharetta-ga.html": "alpharetta",
    "marietta-ga.html": "marietta",
    "sandy-springs-ga.html": "sandy-springs",
    "buckhead-ga.html": "buckhead",
    "johns-creek-ga.html": "johns-creek",
    "remote.html": "remote",
}

# (verb, noun) pairs that stay true for that role. "verb the noun" is the duty line.
PAIRS = {
    "staff-accountant": [
        ("tie", "recs"), ("post", "entries"), ("code", "bills"), ("match", "banks"),
        ("list", "samples"), ("check", "accruals"), ("track", "prepaids"), ("file", "slips"),
        ("clear", "items"), ("count", "stock"), ("help", "close"), ("save", "workpapers"),
        ("review", "invoices"), ("prove", "cash"), ("send", "support"),
    ],
    "senior-accountant": [
        ("own", "recs"), ("review", "entries"), ("lead", "close"), ("check", "flux"),
        ("guide", "staff"), ("tie", "revenue"), ("test", "balances"), ("clear", "items"),
        ("build", "schedules"), ("sign", "binders"), ("map", "accounts"), ("fix", "breaks"),
        ("share", "notes"), ("plan", "tasks"), ("hold", "deadlines"),
    ],
    "accounting-manager": [
        ("run", "close"), ("lead", "team"), ("set", "calendar"), ("review", "work"),
        ("coach", "staff"), ("own", "calendar"), ("check", "flux"), ("plan", "audit"),
        ("lock", "books"), ("track", "tasks"), ("sign", "reports"), ("fix", "breaks"),
        ("teach", "process"), ("hold", "deadlines"), ("share", "status"),
    ],
    "bookkeeper": [
        ("pay", "bills"), ("send", "invoices"), ("match", "banks"), ("code", "expenses"),
        ("clear", "feeds"), ("file", "receipts"), ("track", "sales"), ("count", "cash"),
        ("post", "deposits"), ("save", "files"), ("check", "balances"), ("list", "bills"),
        ("record", "payments"), ("review", "statements"), ("sort", "receipts"),
    ],
    "payroll": [
        ("run", "payroll"), ("file", "taxes"), ("track", "time"), ("check", "garnishments"),
        ("send", "deposits"), ("review", "registers"), ("hold", "calendars"), ("fix", "errors"),
        ("count", "hours"), ("lock", "changes"), ("share", "reports"), ("guide", "managers"),
        ("test", "totals"), ("save", "proofs"), ("plan", "yearend"),
    ],
    "controller": [
        ("own", "close"), ("lead", "team"), ("lock", "books"), ("sign", "reports"),
        ("check", "cash"), ("guide", "staff"), ("plan", "audit"), ("guard", "controls"),
        ("build", "packs"), ("share", "numbers"), ("review", "flux"), ("teach", "process"),
        ("fix", "breaks"), ("map", "systems"), ("test", "controls"),
    ],
    "cfo": [
        ("own", "forecast"), ("lead", "finance"), ("guide", "board"), ("plan", "cash"),
        ("share", "story"), ("review", "budget"), ("check", "lender"), ("build", "model"),
        ("set", "plan"), ("coach", "controller"), ("watch", "runway"), ("explain", "results"),
        ("back", "owners"), ("test", "cases"), ("hold", "cadence"),
    ],
    "tax-manager": [
        ("own", "provision"), ("file", "returns"), ("plan", "tax"), ("lead", "staff"),
        ("check", "calendars"), ("review", "workpapers"), ("guide", "provision"), ("sign", "returns"),
        ("map", "entities"), ("track", "notices"), ("teach", "staff"), ("build", "binders"),
        ("clear", "questions"), ("hold", "deadlines"), ("share", "status"),
    ],
    "audit-manager": [
        ("plan", "audits"), ("lead", "fieldwork"), ("review", "work"), ("test", "controls"),
        ("guide", "seniors"), ("sign", "binders"), ("map", "risks"), ("check", "samples"),
        ("teach", "staff"), ("hold", "budget"), ("share", "findings"), ("clear", "notes"),
        ("build", "programs"), ("fix", "gaps"), ("lock", "files"),
    ],
    "financial-reporting-analyst": [
        ("build", "consolidations"), ("tie", "packs"), ("write", "flux"), ("check", "mappings"),
        ("own", "close"), ("review", "entries"), ("map", "accounts"), ("test", "balances"),
        ("share", "notes"), ("fix", "breaks"), ("hold", "calendar"), ("guide", "reviewers"),
        ("lock", "versions"), ("list", "items"), ("prove", "totals"),
    ],
    "financial-analyst": [
        ("build", "forecasts"), ("own", "budget"), ("check", "variance"), ("model", "cases"),
        ("share", "drivers"), ("update", "outlook"), ("tie", "actuals"), ("plan", "scenarios"),
        ("guide", "operators"), ("review", "trends"), ("map", "drivers"), ("hold", "cadence"),
        ("explain", "gaps"), ("test", "assumptions"), ("save", "versions"),
    ],
}
WHEN = ["daily", "weekly", "monthly", "early", "often"]
CITY_BITS = {
    "atlanta": ["connector", "midtown", "downtown", "marta", "parking", "itp", "otp"],
    "alpharetta": ["windward", "avalon", "northpoint", "ga400", "milton", "roswell"],
    "marietta": ["cobb", "barrett", "kennesaw", "smyrna", "square", "i75"],
    "sandy-springs": ["perimeter", "dunwoody", "hospital", "interchange", "pillhill"],
    "buckhead": ["peachtree", "lenox", "village", "parking", "midtown"],
    "johns-creek": ["medlock", "suwanee", "campus", "bridge", "fulton"],
    "remote": ["laptop", "timezone", "home", "eastern", "tools"],
}

ROLES = [
    {
        "slug": "staff-accountant",
        "name": "Staff Accountant",
        "plural": "staff accountants",
        "words": ["staff", "accountants"],
        "search": "Staff Accountant",
        "pay": "$70K",
        "pay_name": "Staff Accountant",
        "related": ["senior-accountant", "bookkeeper", "accounting-manager"],
        "tries": ["Staff Accountant", "Senior Accountant", "Bookkeeper", "Accounting Specialist"],
        "blurb": "GAAP close work, not only data entry",
    },
    {
        "slug": "senior-accountant",
        "name": "Senior Accountant",
        "plural": "senior accountants",
        "words": ["senior", "accountants"],
        "search": "Senior Accountant",
        "pay": "$95K",
        "pay_name": "Senior Accountant",
        "related": ["staff-accountant", "accounting-manager", "financial-reporting-analyst"],
        "tries": ["Senior Accountant", "Accounting Manager", "Staff Accountant", "Controller"],
        "blurb": "owns harder recs and reviews staff work",
    },
    {
        "slug": "accounting-manager",
        "name": "Accounting Manager",
        "plural": "accounting managers",
        "words": ["accounting", "managers"],
        "search": "Accounting Manager",
        "pay": "$130K",
        "pay_name": "Accounting Manager",
        "related": ["controller", "senior-accountant", "payroll"],
        "tries": ["Accounting Manager", "Controller", "Senior Accountant", "Assistant Controller"],
        "blurb": "runs the close calendar and the team",
    },
    {
        "slug": "bookkeeper",
        "name": "Bookkeeper",
        "plural": "bookkeepers",
        "words": ["bookkeepers"],
        "search": "Bookkeeper",
        "pay": "$70K",
        "pay_name": "Bookkeeper",
        "related": ["staff-accountant", "payroll", "accounting-manager"],
        "tries": ["Bookkeeper", "Staff Accountant", "Payroll Specialist", "Accounts Payable"],
        "blurb": "bills, invoices, and bank recs for smaller firms",
    },
    {
        "slug": "payroll",
        "name": "Payroll",
        "plural": "payroll specialists",
        "words": ["payroll", "specialists"],
        "search": "Payroll Specialist",
        "pay": "$70K",
        "pay_name": "Payroll",
        "related": ["bookkeeper", "staff-accountant", "accounting-manager"],
        "tries": ["Payroll Specialist", "Payroll Manager", "Bookkeeper", "Accounting Manager"],
        "blurb": "payroll specialists and payroll managers",
    },
    {
        "slug": "controller",
        "name": "Controller",
        "plural": "controllers",
        "words": ["controllers"],
        "search": "Controller",
        "pay": "$150K",
        "pay_name": "Controller",
        "related": ["accounting-manager", "cfo", "financial-reporting-analyst"],
        "tries": ["Controller", "Assistant Controller", "Accounting Manager", "VP of Finance"],
        "blurb": "owns the close, the team, and the controls",
        "video": True,
    },
    {
        "slug": "cfo",
        "name": "CFO",
        "plural": "CFOs",
        "words": ["cfos"],
        "search": "CFO",
        "pay": "$215K",
        "pay_name": "CFO / VP of Finance",
        "related": ["controller", "financial-analyst", "accounting-manager"],
        "tries": ["CFO", "VP of Finance", "Controller", "Director of Finance"],
        "blurb": "forecast, board, and lender story, plus VP of Finance searches",
    },
    {
        "slug": "tax-manager",
        "name": "Tax Manager",
        "plural": "tax managers",
        "words": ["tax", "managers"],
        "search": "Tax Manager",
        "pay": "$120K",
        "pay_name": "Tax Manager",
        "related": ["accounting-manager", "audit-manager", "controller"],
        "tries": ["Tax Manager", "Tax Senior", "Controller", "Audit Manager"],
        "blurb": "provision, filings, and busy-season help",
        "tax": True,
    },
    {
        "slug": "audit-manager",
        "name": "Audit Manager",
        "plural": "audit managers",
        "words": ["audit", "managers"],
        "search": "Audit Manager",
        "pay": "$110K",
        "pay_name": "Audit (all levels)",
        "pay_all_levels": True,
        "related": ["tax-manager", "accounting-manager", "controller"],
        "tries": ["Audit Manager", "Audit Senior", "Internal Audit", "Tax Manager"],
        "blurb": "public audit and internal audit searches",
    },
    {
        "slug": "financial-reporting-analyst",
        "name": "Financial Reporting Analyst",
        "plural": "reporting analysts",
        "words": ["reporting", "analysts"],
        "search": "Financial Reporting Analyst",
        "pay": None,
        "pay_name": "Financial Reporting Analyst",
        "related": ["financial-analyst", "senior-accountant", "controller"],
        "tries": ["Financial Reporting Analyst", "SEC Reporting", "Senior Accountant", "Controller"],
        "blurb": "consolidations and flux, not an FP&A seat",
    },
    {
        "slug": "financial-analyst",
        "name": "Financial Analyst",
        "plural": "financial analysts",
        "words": ["financial", "analysts"],
        "search": "Financial Analyst",
        "pay": "$98.5K",
        "pay_name": "FP&A / Financial Analyst",
        "related": ["financial-reporting-analyst", "controller", "cfo"],
        "tries": ["Financial Analyst", "FP&A Analyst", "Senior Financial Analyst", "CFO"],
        "blurb": "budget, forecast, and variance work",
    },
]
# POSITIONS_WE_PLACE_v1 (Gus 11-30): one live-card hub per added position, no city pages.
# The roles, and the reason for each, are in scripts/sf_positions.py; the copy is in scripts/essays.
from sf_positions import AREA_NAMES, POSITION_ROLES  # noqa: E402

ROLES = ROLES + [dict(role, hub_only=True) for role in POSITION_ROLES]
ROLE_BY = {r["slug"]: r for r in ROLES}
CITY_BY = {c["slug"]: c for c in CITIES}


def esc(text):
    return html.escape(text, quote=True)


def toks(text):
    return re.findall(r"\d+\.\d+k|\d+k|[a-z]+|\d+", text.lower())


def safe_sentence(text, city_words, role_words):
    ws = toks(text)
    cities = {w.lower() for w in city_words}
    roles = {w.lower() for w in role_words}
    if len(ws) < 6:
        return bool(set(ws) & cities and set(ws) & roles)
    for i in range(len(ws) - 5):
        gram = set(ws[i : i + 6])
        if not (gram & cities and gram & roles):
            return False
    return True


def make_sentence(city_words, role_words, tail_words):
    parts = list(city_words) + [w.lower() for w in role_words] + list(tail_words)
    if len(parts) < 6 or len(parts) > 7:
        return None
    text = " ".join(parts) + "."
    text = text[0].upper() + text[1:]
    if not safe_sentence(text, city_words, role_words):
        return None
    return text


MIDDLES = ["the", "each", "our", "new", "key", "raw", "old", "all", "one", "any"]


def tail_for(pair, need, when=None, middle="the"):
    verb, noun = pair
    if need == 4:
        return [verb, middle, noun, when or "now"]
    if need == 3:
        return [verb, middle, noun]
    if need == 2:
        return [verb, noun]
    if need == 1:
        return [verb]
    return None


def sentences_for(city_words, role, limit=260):
    need = 6 - len(city_words) - len(role["words"])
    if need < 1 or need > 4:
        raise SystemExit(f"bad tail length for {role['slug']} {city_words}")
    out = []
    seen = set()
    pairs = PAIRS[role["slug"]]
    verbs = []
    nouns = []
    for verb, noun in pairs:
        if verb not in verbs:
            verbs.append(verb)
        if noun not in nouns:
            nouns.append(noun)
    # Curated pairs first, then frames that stay readable with every noun.
    frames = ["check", "review", "update", "track", "list", "share", "learn", "finish"]
    combos = []
    seen_pairs = set()
    for verb, noun in pairs:
        if (verb, noun) not in seen_pairs:
            seen_pairs.add((verb, noun))
            combos.append((verb, noun))
    for frame in frames:
        for noun in nouns:
            pair = (frame, noun)
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                combos.append(pair)
    middles = MIDDLES if need >= 3 else ["the"]
    whens = WHEN if need == 4 else [None]
    for middle in middles:
        for when in whens:
            for pair in combos:
                tail = tail_for(pair, need, when, middle)
                sent = make_sentence(city_words, role["words"], tail)
                if sent and sent not in seen:
                    seen.add(sent)
                    out.append(sent)
                if len(out) >= limit:
                    return out
    if need == 2 and len(out) < limit:
        for when in ("daily", "weekly", "monthly", "early"):
            for pair in combos:
                tail = [pair[0], pair[1], when]
                sent = make_sentence(city_words, role["words"], tail)
                if sent and sent not in seen:
                    seen.add(sent)
                    out.append(sent)
                if len(out) >= limit:
                    return out
    return out


def city_local_sentences(city, role):
    need = 6 - len(city["words"]) - len(role["words"])
    bits = CITY_BITS[city["slug"]]
    out = []
    verbs = ["know", "use", "serve", "cross", "learn"]
    for bit in bits:
        for verb in verbs:
            if need == 1:
                tail = [verb]
            elif need == 2:
                tail = [verb, bit]
            elif need == 3:
                tail = [verb, "the", bit]
            else:
                tail = [verb, "the", bit, "well"]
            sent = make_sentence(city["words"], role["words"], tail)
            if sent:
                out.append(sent)
    if city["slug"] == "remote":
        extras = []
        for tail in (
            ["confirm", "pay", "state"],
            ["skip", "office", "drives"],
            ["share", "live", "tools"],
            ["overlap", "east", "hours"],
        ):
            if len(tail) == need:
                sent = make_sentence(city["words"], role["words"], tail)
                if sent:
                    extras.append(sent)
            elif need == 4 and len(tail) == 3:
                sent = make_sentence(city["words"], role["words"], tail + ["now"])
                if sent:
                    extras.append(sent)
        out.extend(extras)
    return out


def pay_sentences(city_words, role):
    need = 6 - len(city_words) - len(role["words"])
    amount = role["pay"] or ""
    bank = {
        4: [
            ["cite", amount or "no", "median", "pay"] if amount else ["lack", "an", "own", "median"],
            ["read", "the", "2026", "guide"],
            ["cite", "805", "survey", "forms"],
            ["span", "January", "through", "October"],
        ],
        3: [
            ["cite", amount or "no", "median"] if amount else ["lack", "own", "median"],
            ["read", "2026", "guide"],
            ["cite", "805", "forms"],
            ["span", "January", "October"],
        ],
        2: [
            ["cite", amount or "805"] if amount else ["no", "median"],
            ["read", "guide"],
            ["cite", "805"],
        ],
        1: [["cite"], ["read"]],
    }
    if role.get("pay_all_levels"):
        bank[4].append(["mean", "all", "audit", "levels"])
        bank[3].append(["mean", "all", "levels"])
    if role["slug"] == "cfo":
        bank[4].append(["blend", "CFO", "and", "VP"])
        bank[3].append(["blend", "CFO", "VP"])
    if role["slug"] == "payroll":
        bank[4].append(["blend", "both", "pay", "levels"])
        bank[3].append(["blend", "pay", "levels"])
    out = []
    for tail in bank.get(need, []):
        if len(tail) != need:
            continue
        sent = make_sentence(city_words, role["words"], tail)
        if sent:
            out.append(sent)
    return out


def faq_blocks(city_words, role):
    """Questions and answers that keep a city token and a role token in every 6-word window."""
    place = " ".join(city_words)
    who = " ".join(w.lower() for w in role["words"])
    raw = [
        (f"How do {place} {who} start?", [f"{place} {who} use the form.", f"{place} {who} get a quote."]),
        (f"Can {place} {who} work contract?", [f"{place} {who} can work contract.", f"{place} {who} can work direct."]),
        (f"Do {place} {who} need CPA?", [f"{place} {who} need CPA sometimes.", f"{place} {who} match the need."]),
        (f"Will {place} {who} record video?", [f"{place} {who} can record intros.", f"{place} {who} may skip intros."]),
        (f"Where do {place} {who} work?", [f"{place} {who} work this market.", f"{place} {who} cover this search."]),
    ]
    blocks = []
    for q, answers in raw:
        if not safe_sentence(q, city_words, role["words"]):
            continue
        good = []
        for answer in answers:
            text = answer[0].upper() + answer[1:]
            if not text.endswith("."):
                text += "."
            if safe_sentence(text, city_words, role["words"]):
                good.append(text)
        if not good:
            continue
        question = q[0].upper() + q[1:]
        if not question.endswith("?"):
            question += "?"
        blocks.append((question, good))
    return blocks


def paragraphize(sents, size=4):
    chunks = []
    for i in range(0, len(sents), size):
        chunks.append(" ".join(sents[i : i + size]))
    return chunks


def page_copy(kind, role, city):
    """Return dict of sentence groups. kind is city, hub, or index."""
    if kind == "index":
        city_words = ["Directory"]
        groups = []
        for r in ROLES:
            sents = sentences_for(city_words, r, 36)
            for c in CITIES:
                name_bits = [w.lower() for w in c["words"]]
                need = 6 - 1 - len(r["words"])
                if need == 4:
                    tail = ["open", name_bits[0], "pages", "now"]
                elif need == 3:
                    tail = ["open", name_bits[0], "pages"]
                elif need == 2:
                    tail = ["open", name_bits[0]]
                else:
                    tail = ["open"]
                sent = make_sentence(city_words, r["words"], tail)
                if sent and sent not in sents:
                    sents.append(sent)
            if sents:
                groups.append((r["name"], sents))
        return {"groups": groups, "faqs": []}
    if kind == "hub":
        city_words = ["Metro"]
        sents = sentences_for(city_words, role, 320)
        local = []
        for c in CITIES:
            bit = c["words"][0].lower()
            need = 6 - len(city_words) - len(role["words"])
            if need == 4:
                tail = ["cover", bit, "firms", "too"]
            elif need == 3:
                tail = ["cover", bit, "firms"]
            elif need == 2:
                tail = ["cover", bit]
            else:
                tail = ["cover"]
            sent = make_sentence(city_words, role["words"], tail)
            if sent:
                local.append(sent)
        faqs = faq_blocks(city_words, role)
        return {"sents": sents, "local": local, "pay": pay_sentences(city_words, role), "faqs": faqs}
    sents = sentences_for(city["words"], role, 320)
    local = city_local_sentences(city, role)
    pay = pay_sentences(city["words"], role)
    faqs = faq_blocks(city["words"], role)
    return {"sents": sents, "local": local, "pay": pay, "faqs": faqs}


def h1_for(kind, role, city):
    if kind == "index":
        return "Accounting and Finance Recruiters by Role"
    if kind == "hub":
        return f"{role['name']} Recruiters"
    if city["slug"] == "remote":
        return f"{role['name']} Recruiters for Remote Roles"
    if role["slug"] == "controller" and city["slug"] == "atlanta":
        return "Controller Recruiters in Atlanta"
    return f"{role['name']} Recruiters in {city['name']}, GA"


def fit_title(core):
    # SFG_FULL_NAME_v1 (Gus 12-04: the site says "Staff Financial Group" everywhere). The brand used to be
    # " | Staff Financial" within 60 characters. The same pages keep it now, as the full name: the limit for a
    # branded title grows by the 6 characters " Group" adds, so no page gains or loses the brand.
    brand = " | Staff Financial Group"
    options = [
        core + brand,
        core,
        core.replace(", GA", ""),
        core.replace(" Recruiters in ", ", ").replace(", GA", ""),
        core.replace("Financial Reporting Analyst", "Reporting Analyst").replace(", GA", ""),
        core.replace("Financial Reporting Analyst", "Reporting Analyst").replace(" Recruiters in ", ", ").replace(", GA", ""),
    ]
    for i, item in enumerate(options):
        item = " ".join(item.split())
        if item and len(item) <= (66 if i == 0 else 60):
            return item
    raise SystemExit(f"title too long ({len(core)}): {core}")


def title_for(kind, role, city):
    if kind == "index":
        return fit_title("Finance Recruiters by Role")
    if kind == "hub":
        return fit_title(f"{role['name']} Recruiters, Metro Atlanta")
    if city and city["slug"] == "remote":
        return fit_title(f"{role['name']} Recruiters, Remote")
    return fit_title(f"{role['name']} Recruiters in {city['name']}, GA")


def meta_for(kind, role, city):
    if kind == "index":
        text = "Finance recruiters by role for metro Atlanta. Counts come from the public candidate search. Direct Hire, contract, and interim."
    elif kind == "hub" and role.get("hub_only"):
        text = role["desc"]
        if not 120 <= len(text) <= 158:
            raise SystemExit(f"{role['slug']}: meta is {len(text)} characters, want 120 to 158")
    elif kind == "hub":
        text = f"{role['name']} recruiters for metro Atlanta. Direct Hire, contract, and interim. Counts are from the public search."
    elif city["slug"] == "remote":
        text = f"{role['name']} recruiters for remote roles. The page says when the remote flag is too rare and the metro pool is used."
    elif role["slug"] == "controller" and city["slug"] == "atlanta":
        text = "Controller recruiters in Atlanta. Direct Hire, contract, and interim. Counts come from the public metro candidate search."
    else:
        text = f"{role['name']} recruiters in {city['name']}, GA. Direct Hire, contract, and interim. Public search counts are on the page."
    if len(text) > 160:
        text = text[:157].rsplit(" ", 1)[0] + "."
    if len(text) > 160:
        raise SystemExit(f"meta too long: {text}")
    return text


def slug_for(kind, role, city):
    if kind == "index":
        return "finance-recruiters"
    if kind == "hub":
        return f"{role['slug']}-recruiters"
    return f"{role['slug']}-recruiters-{city['slug']}"


def all_pages():
    pages = [{"kind": "index", "role": None, "city": None}]
    for role in ROLES:
        pages.append({"kind": "hub", "role": role, "city": None})
        if role.get("hub_only"):
            continue
        for city in CITIES:
            pages.append({"kind": "city", "role": role, "city": city})
    for p in pages:
        p["slug"] = slug_for(p["kind"], p["role"], p["city"])
        p["h1"] = h1_for(p["kind"], p["role"], p["city"])
        p["title"] = title_for(p["kind"], p["role"], p["city"])
        p["meta"] = meta_for(p["kind"], p["role"], p["city"])
        p["canonical"] = f"{SITE}/{p['slug']}"
    expected = 1 + sum(1 if r.get("hub_only") else 1 + len(CITIES) for r in ROLES)
    if len(pages) != expected:
        raise SystemExit(f"expected {expected} pages, got {len(pages)}")
    return pages


def is_position_page(page):
    """POSITIONS_WE_PLACE_v1: a hub-only position page (live search, no city pages)."""
    return bool(page.get("role") and page["role"].get("hub_only"))


def make_live_only(page):
    """No baked-in cards, no counts: js/controller-search.js fills the grid on load."""
    page.update(cards=[], skills=[], facts=None, live_only=True, sample_note=None,
                remote_label=False, used_hub_cards=False)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "sfg-role-city-build"})
    last = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=70) as res:
                return json.loads(res.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(min(12, 1.6 * (attempt + 1)))
    raise RuntimeError(f"{url} failed: {last}")


ALLOW_TITLE = {
    "staff-accountant": r"\b(staff accountant|junior accountant|accountant i)\b",
    "senior-accountant": r"\b(senior accountant|sr\.? accountant)\b",
    "accounting-manager": r"\b(accounting manager|manager of accounting)\b",
    "bookkeeper": r"\bbookkeeper\b",
    "payroll": r"\bpayroll\b",
    "controller": r"\b(controller|assistant controller|asst\.? controller)\b",
    "cfo": r"\b(cfo|chief financial|interim cfo|vp of finance|vp finance|vice president of finance)\b",
    "tax-manager": r"\btax manager\b",
    "audit-manager": r"\b(audit manager|internal audit manager|assurance manager)\b",
    "financial-reporting-analyst": r"\b(financial reporting|reporting analyst|sec reporting)\b",
    "financial-analyst": r"\b(financial analyst|fp&a|fp and a)\b",
}
DROP_TITLE = re.compile(
    r"\b(fleet|depot|key holder|sergeant|immigration|campus operations|"
    r"baker|barista|nurse|driver|warehouse|retail)\b",
    re.I,
)
JUNK_SKILL = re.compile(
    r"\b(baking|beta alpha psi|cpr|first aid|culinary|barista|yoga|welding|cdl)\b",
    re.I,
)


def normalize_title(title):
    title = " ".join(title.split())
    if re.search(r"consultant\s*\(\s*interim\s+cfo\b", title, re.I):
        return "Interim CFO"
    title = re.sub(r"\s+[@|]\s+.+$", "", title)
    title = re.sub(r"\s+-\s+.+$", "", title)
    title = re.sub(r"\s+\b(at|with)\b\s+.+$", "", title, flags=re.I)
    title = title.strip(" -")
    if title.count("(") != title.count(")"):
        return ""
    return title


def title_allowed(title, role_slug):
    if not title or DROP_TITLE.search(title):
        return False
    if re.search(r"\b(scout|blind|permanent)\b", title, re.I):
        return False
    if role_slug == "staff-accountant" and re.search(r"\b(senior|manager|controller|cfo)\b", title, re.I):
        return False
    if role_slug == "financial-analyst" and re.search(r"\breporting\b", title, re.I):
        return False
    if role_slug == "financial-reporting-analyst" and not re.search(r"\breporting\b", title, re.I):
        return False
    pattern = ALLOW_TITLE.get(role_slug)
    if pattern and not re.search(pattern, title, re.I):
        return False
    if role_slug is None:
        return any(re.search(pat, title, re.I) for pat in ALLOW_TITLE.values())
    return True


def clean_card(item, role_slug=None):
    title = item.get("title")
    if not isinstance(title, str):
        return None
    title = normalize_title(title)
    if not title or title.startswith("{") or "'name'" in title.lower():
        return None
    title = title[:120]
    if not title_allowed(title, role_slug):
        return None
    city = item.get("city") or ""
    state = item.get("state") or ""
    if not isinstance(city, str):
        city = ""
    if not isinstance(state, str):
        state = ""
    city = " ".join(city.split())
    state = " ".join(state.split())
    if city.islower() or city.isupper():
        city = city.title()
    years = item.get("years")
    if isinstance(years, str) and years.strip().isdigit():
        years = int(years.strip())
    if not isinstance(years, (int, float)) or years <= 0:
        years = None
    else:
        years = int(round(years))
    skills = []
    for skill in item.get("skills") or []:
        if not isinstance(skill, str):
            continue
        skill = " ".join(skill.split())
        low = skill.lower()
        if not skill or len(skill) > 40:
            continue
        if re.search(r"\b(scout|blind|permanent)\b", skill, re.I) or JUNK_SKILL.search(skill):
            continue
        if any(bad in low for bad in ("university", "college", " inc", " llc", "school")):
            continue
        if skill not in skills:
            skills.append(skill)
        if len(skills) == 6:
            break
    ref = item.get("ref") or ""
    if not isinstance(ref, str) or not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$", ref):
        ref = ""
    return {
        "ref": ref,
        "title": title,
        "city": city,
        "state": state,
        "years": years,
        "skills": skills,
    }


def search_cards(title, zip_code, miles, role_slug=None):
    if not zip_code:
        return []
    params = {
        "title": title,
        "zip": zip_code,
        "miles": miles or "25",
        "min_years": "",
        "skills": "",
        "edu": "",
    }
    url = SEARCH_URL + "?" + urllib.parse.urlencode(params)
    data = fetch_json(url)
    cards = []
    for item in data.get("results") or []:
        card = clean_card(item, role_slug)
        if card:
            cards.append(card)
        if len(cards) == 9:
            break
    return cards


def search_filters(title):
    url = FILTERS_URL + "?" + urllib.parse.urlencode({"title": title})
    try:
        data = fetch_json(url)
    except Exception:
        return []
    skills = []
    for skill in data.get("skills") or []:
        if isinstance(skill, str):
            skill = " ".join(skill.split())
            if skill and skill not in skills:
                skills.append(skill)
        if len(skills) == 16:
            break
    return skills


def allowed_card(card):
    blob = " ".join([card.get("title") or ""] + list(card.get("skills") or []))
    return re.search(r"\b(scout|blind|permanent)\b", blob, re.I) is None


def card_signature(cards):
    payload = json.dumps(cards, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def load_cache(path):
    if not path or not Path(path).exists():
        return {}
    return json.loads(Path(path).read_text())


def save_cache(path, data):
    if not path:
        return
    Path(path).write_text(json.dumps(data))


def gather_api(pages, cache_path, use_cache):
    cache = load_cache(cache_path) if use_cache else {}
    needed = []
    for page in pages:
        if page["kind"] == "index":
            page["cards"] = []
            page["skills"] = []
            continue
        role = page["role"]
        if page["kind"] == "hub":
            zip_code, miles = "30303", "40"
        elif page["city"]["slug"] == "remote":
            page["cards"] = []
            page["skills"] = cache.get("filters", {}).get(role["search"], [])
            needed.append(("filters", role["search"]))
            continue
        else:
            zip_code, miles = page["city"]["zip"], page["city"]["miles"]
        key = f"{role['search']}|{zip_code}|{miles}"
        page["search_key"] = key
        if key in cache.get("cards", {}):
            page["cards"] = cache["cards"][key]
        else:
            needed.append(("cards", key, role["search"], zip_code, miles))
        if role["search"] in cache.get("filters", {}):
            page["skills"] = cache["filters"][role["search"]]
        else:
            needed.append(("filters", role["search"]))
    if "Accountant|30303|40" not in cache.get("cards", {}):
        needed.append(("cards", "Accountant|30303|40", "Accountant", "30303", "40"))
    card_jobs = [job for job in needed if job[0] == "cards"]
    filter_jobs = sorted({job[1] for job in needed if job[0] == "filters"})
    cards_out = dict(cache.get("cards", {}))
    filters_out = dict(cache.get("filters", {}))

    def card_job(job):
        _, key, title, zip_code, miles = job
        role_slug = None
        for role in ROLES:
            if role["search"] == title or role["name"] == title:
                role_slug = role["slug"]
                break
        if title == "Accountant":
            role_slug = None
        try:
            return key, search_cards(title, zip_code, miles, role_slug), None
        except Exception:
            return key, None, job

    def filter_job(title):
        return "filter:" + title, search_filters(title), None

    failed = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(card_job, job) for job in card_jobs]
        futures += [pool.submit(filter_job, title) for title in filter_jobs]
        for fut in as_completed(futures):
            key, value, job = fut.result()
            if key.startswith("filter:"):
                filters_out[key.split(":", 1)[1]] = value
                continue
            if value is None:
                failed.append(job)
                continue
            cards_out[key] = value
            save_cache(cache_path, {"cards": cards_out, "filters": filters_out})
    failed_keys = set()
    for job in failed:
        _, key, title, zip_code, miles = job
        print(f"retry {title} {zip_code}")
        time.sleep(2)
        try:
            role_slug = next((r["slug"] for r in ROLES if r["search"] == title), None)
            cards_out[key] = search_cards(title, zip_code, miles, role_slug)
            save_cache(cache_path, {"cards": cards_out, "filters": filters_out})
        except Exception as exc:  # noqa: BLE001
            print(f"search error {key}: {exc}")
            failed_keys.add(key)
    for page in pages:
        if page["kind"] == "index":
            page["cards"] = refilter_cards(cards_out.get("Accountant|30303|40", []), None)
            page["skills"] = []
            page["remote_label"] = True
            page["fetch_failed"] = "Accountant|30303|40" in failed_keys and not page["cards"]
            continue
        role = page["role"]
        page["skills"] = filters_out.get(role["search"], page.get("skills") or [])
        key = page.get("search_key")
        raw_cards = refilter_cards(cards_out.get(key, []), role["slug"])
        page["fetch_failed"] = key in failed_keys
        if page["kind"] == "city" and page["city"]["slug"] == "remote":
            page["cards"] = raw_cards
            page["remote_label"] = True
        else:
            page["cards"] = raw_cards
    hubs = {}
    for page in pages:
        if page["kind"] == "hub":
            hubs[page["role"]["slug"]] = page.get("cards") or []
    for page in pages:
        if page["kind"] != "city":
            continue
        role_slug = page["role"]["slug"]
        if page["city"]["slug"] == "remote" or len(page.get("cards") or []) < 3:
            # FINISH_HELD_ROLE_PAGES_v1 (Gus 11-29): no copied metro cards on a city page.
            # The page ships with its own copy and the live search fills the grid.
            page["cards"] = []
            page["live_only"] = True
            page["remote_label"] = False
            page["used_hub_cards"] = False
    save_cache(cache_path, {"cards": cards_out, "filters": filters_out})
    return pages


def refilter_cards(cards, role_slug):
    out = []
    for card in cards or []:
        if not isinstance(card, dict) or not allowed_card(card):
            continue
        title = normalize_title(card.get("title") or "")
        if not title_allowed(title, role_slug):
            continue
        skills = []
        for skill in card.get("skills") or []:
            if not isinstance(skill, str) or JUNK_SKILL.search(skill):
                continue
            if re.search(r"\b(scout|blind|permanent)\b", skill, re.I):
                continue
            skills.append(skill)
        item = dict(card)
        item["title"] = title
        item["skills"] = skills[:6]
        out.append(item)
        if len(out) == 9:
            break
    return out


def years_label(years):
    if years == 1:
        return "1 year of experience"
    return f"{years} years of experience"


def render_cards(cards, remote_label=False):
    parts = []
    for card in cards:
        where = ", ".join(bit for bit in (card["city"], card["state"]) if bit)
        chips = "".join(f'<span class="talent-chip">{esc(skill)}</span>' for skill in card["skills"])
        years = f'<p class="talent-years">{esc(years_label(card["years"]))}</p>' if card["years"] else ""
        where_html = f'<p class="talent-where">{esc(where.upper())}</p>' if where else ""
        if remote_label:
            where_html += '<p class="talent-years">Open to remote</p>'
        check = ""
        if card["ref"]:
            check = f'<input type="checkbox" class="talent-check" aria-label="Select this {esc(card["title"])}">'
        link = ""
        if card["ref"]:
            href = "https://100xrecruiting.com/share/" + urllib.parse.quote(card["ref"]) + "#request-resume"
            link = f'<a class="talent-request" href="{esc(href)}" target="_blank" rel="noopener noreferrer">Request this candidate</a>'
        parts.append(
            f'<article class="talent-card" data-ref="{esc(card["ref"])}">'
            f'<div class="talent-card-top"><h3>{esc(card["title"])}</h3>{check}</div>'
            f"{where_html}{years}<hr class=\"talent-rule\">"
            f'{f"<div class=\"talent-chips\">{chips}</div>" if chips else ""}{link}</article>'
        )
    return "\n".join(parts)


def render_widget(page):
    role = page["role"]
    cards = page.get("cards") or []
    skills = page.get("skills") or []
    if page["kind"] == "index":
        title = ""
        place = "by role"
        zip_code = ""
        miles = "25"
        zip_attr = ""
        miles_attr = ""
    elif page["kind"] == "hub":
        title = role["search"]
        place = "in metro Atlanta"
        zip_code = "30303"
        miles = "40"
        zip_attr = zip_code
        miles_attr = miles
    elif page["city"]["slug"] == "remote":
        title = role["search"]
        place = "for remote roles"
        zip_code = ""
        miles = "25"
        zip_attr = ""
        miles_attr = ""
    else:
        title = role["search"]
        place = f"in {page['city']['name']}"
        zip_code = page["city"]["zip"]
        miles = page["city"]["miles"]
        zip_attr = zip_code
        miles_attr = miles
    role_label = role["name"] if role else "accounting hire"
    skill_boxes = []
    for skill in skills:
        skill_boxes.append(
            f'<label><input type="checkbox" value="{esc(skill)}"> {esc(skill)}</label>'
        )
    skill_html = "".join(skill_boxes)
    skill_msg = ""
    edu = [
        ("", "Any"),
        ("certification", "Certification"),
        ("associates", "Associates"),
        ("bachelors", "Bachelors"),
        ("masters", "Masters"),
        ("doctorate", "Doctorate"),
    ]
    edu_html = "".join(
        f'<label><input type="radio" name="talent-edu" value="{esc(val)}"{" checked" if val=="" else ""}> {esc(label)}</label>'
        for val, label in edu
    )
    years = [("", "Any"), ("1", "1+ years"), ("3", "3+ years"), ("5", "5+ years"), ("7", "7+ years"), ("10", "10+ years"), ("15", "15+ years")]
    years_html = "".join(
        f'<label><input type="radio" name="talent-years" value="{esc(val)}"{" checked" if val=="" else ""}> {esc(label)}</label>'
        for val, label in years
    )
    # The 100X search takes 10, 25 or 50 miles and reads anything else as 25
    # (js/controller-search.js snaps the same way).
    mile_opts = []
    shown_miles = miles if miles in ("10", "25", "50") else "25"
    for mile in ("10", "25", "50"):
        sel = " selected" if mile == shown_miles else ""
        mile_opts.append(f'<option value="{mile}"{sel}>{mile} miles</option>')
    loc_on = " is-set" if zip_code else ""
    if not cards:
        count = '<p id="talent-count" class="talent-count" aria-live="polite" hidden></p>'
    elif len(cards) == 1:
        count = '<p id="talent-count" class="talent-count" aria-live="polite">Top 1 candidate</p>'
    else:
        count = f'<p id="talent-count" class="talent-count" aria-live="polite">Top {len(cards)} candidates</p>'
    banner = f'''<div id="talent-banner" class="talent-banner">
      <div>
        <h3 class="talent-banner-title">Ready to hire?</h3>
        <p>Select up to 5 candidates to share with a recruiter or call {PHONE_LINKS}.</p>
      </div>
      <a id="talent-connect" class="talent-connect" href="/opt-in.html">Connect with recruiter</a>
    </div>''' if cards else f'''<div id="talent-banner" class="talent-banner" hidden>
      <div>
        <h3 class="talent-banner-title">Ready to hire?</h3>
        <p>Select up to 5 candidates to share with a recruiter or call {PHONE_LINKS}.</p>
      </div>
      <a id="talent-connect" class="talent-connect" href="/opt-in.html">Connect with recruiter</a>
    </div>'''
    empty = '<div id="talent-empty" hidden></div>'
    grid_hidden = "" if cards else " hidden"
    remote_note = ""
    if page.get("sample_note"):
        remote_note = f'<p class="ctrl-note">{esc(page["sample_note"])}</p>'
    elif page.get("remote_label"):
        remote_note = '<p class="ctrl-note">These profiles have work mode set to remote.</p>'
    elif page.get("used_hub_cards"):
        remote_note = '<p class="ctrl-note">A wider metro Atlanta set is shown for this role.</p>'
    sig = card_signature(cards)
    tries = ""
    if role:
        try_bits = []
        for label in role["tries"]:
            match = next((r for r in ROLES if r["name"].lower() == label.lower() or r["search"].lower() == label.lower()), None)
            if match and page["kind"] == "city":
                href = f"/{match['slug']}-recruiters-{page['city']['slug']}"
                try_bits.append(f'<a href="{href}">{esc(label)}</a>')
            elif match and page["kind"] == "hub":
                try_bits.append(f'<a href="/{match["slug"]}-recruiters">{esc(label)}</a>')
            else:
                try_bits.append(f'<button type="button" data-title="{esc(label)}">{esc(label)}</button>')
        tries = '<p class="ctrl-hint">Try: ' + " · ".join(try_bits) + "</p>"
    skill_block = skill_html or ""
    return f'''<!-- WIDGET:{sig} -->
<section class="ctrl-band talent-band" id="talent-results" data-prerendered="1" data-zip="{esc(zip_attr)}" data-miles="{esc(miles_attr)}" data-place="{esc(place)}">
  <div class="container">
    <h2>{"Preview accounting talent" if page["kind"] == "index" else "Discover your next " + esc(role_label)}</h2>
    <h3 class="talent-headline">Available <b id="talent-role">{esc(title or ("accounting" if page["kind"] == "index" else role_label))}</b> talent for hire <span id="talent-place">{esc(place)}</span></h3>
    <div class="talent-title-row">
      <div class="talent-title-wrap">
        <label class="talent-title">
          <span>Job Title</span>
          <input id="talent-title" type="text" value="{esc(title)}" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="talent-suggest" aria-label="Job Title">
        </label>
        <button type="button" class="talent-clear-title" id="talent-clear-title" aria-label="Clear job title">×</button>
        <ul id="talent-suggest" class="talent-suggest" role="listbox" hidden></ul>
      </div>
      <button type="button" class="talent-preview" id="talent-preview">Preview candidates</button>
    </div>
    <div class="talent-pills">
      <div class="talent-pill-wrap">
        <button type="button" class="talent-pill{loc_on}" data-panel-open="location" aria-expanded="false" aria-controls="talent-panel-location">Location</button>
        <div class="talent-panel" id="talent-panel-location" hidden>
          <div class="talent-panel-head"><span>LOCATION</span><button type="button" data-panel-close aria-label="Close">×</button></div>
          <div class="talent-panel-body">
            <label class="talent-field">ZIP
              <input id="talent-zip" type="text" inputmode="numeric" maxlength="10" autocomplete="postal-code" placeholder="30009" value="{esc(zip_code)}">
            </label>
            <label class="talent-field">Miles
              <select id="talent-miles">{''.join(mile_opts)}</select>
            </label>
            <p id="talent-zip-error" class="talent-panel-msg talent-zip-error" hidden>Enter a 5-digit ZIP.</p>
          </div>
          <div class="talent-panel-foot">
            <button type="button" class="talent-panel-clear" data-clear="location">Clear</button>
            <button type="button" class="talent-apply" data-apply="location">Apply Filter</button>
          </div>
        </div>
      </div>
      <div class="talent-pill-wrap">
        <button type="button" class="talent-pill" data-panel-open="skills" aria-expanded="false" aria-controls="talent-panel-skills">Skills</button>
        <div class="talent-panel" id="talent-panel-skills" hidden>
          <div class="talent-panel-head"><span>SKILLS</span><button type="button" data-panel-close aria-label="Close">×</button></div>
          <div class="talent-panel-body">
            <div id="talent-skills-list" class="talent-checks">{skill_block}</div>
            <p id="talent-skills-msg" class="talent-panel-msg"{'' if skill_msg else ' hidden'}>{esc(skill_msg)}</p>
          </div>
          <div class="talent-panel-foot">
            <button type="button" class="talent-panel-clear" data-clear="skills">Clear</button>
            <button type="button" class="talent-apply" data-apply="skills">Apply Filter</button>
          </div>
        </div>
      </div>
      <div class="talent-pill-wrap">
        <button type="button" class="talent-pill" data-panel-open="education" aria-expanded="false" aria-controls="talent-panel-education">Education</button>
        <div class="talent-panel" id="talent-panel-education" hidden>
          <div class="talent-panel-head"><span>EDUCATION</span><button type="button" data-panel-close aria-label="Close">×</button></div>
          <div class="talent-panel-body"><div id="talent-edu" class="talent-checks">{edu_html}</div></div>
          <div class="talent-panel-foot">
            <button type="button" class="talent-panel-clear" data-clear="education">Clear</button>
            <button type="button" class="talent-apply" data-apply="education">Apply Filter</button>
          </div>
        </div>
      </div>
      <div class="talent-pill-wrap">
        <button type="button" class="talent-pill" data-panel-open="years" aria-expanded="false" aria-controls="talent-panel-years">Years of Experience</button>
        <div class="talent-panel" id="talent-panel-years" hidden>
          <div class="talent-panel-head"><span>YEARS OF EXPERIENCE</span><button type="button" data-panel-close aria-label="Close">×</button></div>
          <div class="talent-panel-body"><div id="talent-years" class="talent-checks">{years_html}</div></div>
          <div class="talent-panel-foot">
            <button type="button" class="talent-panel-clear" data-clear="years">Clear</button>
            <button type="button" class="talent-apply" data-apply="years">Apply Filter</button>
          </div>
        </div>
      </div>
      <button type="button" class="talent-clear" data-clear="all">Clear Filters</button>
    </div>
    {count}
    <p id="talent-limit" class="talent-limit" hidden></p>
    {banner}
    <div id="talent-grid" class="talent-grid"{grid_hidden}>
      {render_cards(cards, page.get("remote_label"))}
    </div>
    {empty}
    {remote_note}
    <p class="ctrl-note talent-note">Preview candidates from our live talent network. No names, employers, or schools are shown.</p>
    <p class="ctrl-paths">
      <a href="/services.html">Direct Hire</a> ·
      <a href="/temps.html">Contract</a> ·
      <a href="/temps.html">Temp</a> ·
      <a href="/services.html">Executive Search</a> ·
      <a href="/salary-guide-2027">Atlanta Salary Guide</a> ·
      <a href="#get-started">Get Started</a>
    </p>
    {tries}
  </div>
</section>
<!-- /WIDGET -->'''


def render_faq(faqs):
    blocks = []
    for question, answers in faqs:
        paras = "".join(f"<p>{esc(answer)}</p>" for answer in answers)
        blocks.append(
            f'<details class="faq-item"><summary><h3>{esc(question)}</h3></summary>{paras}</details>'
        )
    return "\n".join(blocks)


def link_sentence(href, text):
    return f'<li><a href="{esc(href)}">{esc(text)}</a></li>'


def related_html(page):
    if is_position_page(page):
        return position_related_html(page["role"])
    return prose.related_html(page, CITY_BY, ROLE_BY, NEARBY, LOC_PAGE)


def position_related_html(role):
    """Related roles and area pages for a hub-only position page (it has no city pages)."""
    items = [link_sentence(f"/{slug}-recruiters", f"{ROLE_BY[slug]['name']} recruiters") for slug in role["related"]]
    for slug in role["areas"]:
        href = f"/accounting-recruiters/{slug}"
        label = "Accounting recruiters for remote roles" if slug == "remote" else f"Accounting recruiters in {AREA_NAMES[slug]}"
        items.append(link_sentence(href, label))
    items.append(link_sentence("/accounting-recruiters/", "All locations we serve"))
    items.append(link_sentence("/salary-guide-2027", "2027 Salary Guide"))
    items.append(link_sentence("/#positions", "Every position we place"))
    return '<ul class="role-links">' + "".join(items) + "</ul>"


def _related_html_unused(page):
    if page["kind"] == "index":
        items = []
        for role in ROLES:
            items.append(link_sentence(f"/{role['slug']}-recruiters", f"Directory {role['words'][0]} pages open now."))
        return "<ul class=\"role-links\">" + "".join(items) + "</ul>"
    role = page["role"]
    items = []
    if page["kind"] == "hub":
        for city in CITIES:
            text = make_sentence(["Metro"], role["words"], ["open", city["words"][0].lower(), "page", "now"][: 6 - 1 - len(role["words"])])
            if not text:
                need = 6 - 1 - len(role["words"])
                tail = (["open", city["words"][0].lower(), "page", "now"])[:need]
                text = make_sentence(["Metro"], role["words"], tail)
            if text:
                items.append(link_sentence(f"/{role['slug']}-recruiters-{city['slug']}", text))
        for slug in role["related"]:
            other = ROLE_BY[slug]
            need = 6 - 1 - len(role["words"])
            tail = (["link", other["words"][0], "pages", "now"])[:need]
            text = make_sentence(["Metro"], role["words"], tail)
            if text:
                items.append(link_sentence(f"/{slug}-recruiters", text))
        items.append(link_sentence("/finance-recruiters", "Metro " + role["words"][0] + " index pages too." if False else make_sentence(["Metro"], role["words"], (["open", "the", "directory", "now"])[: 6 - 1 - len(role["words"])]) or "Role index"))
        # fix last item if make_sentence returned and we double wrapped poorly
        return "<ul class=\"role-links\">" + "".join(bit for bit in items if "Role index" not in bit) + "</ul>"
    city = page["city"]
    for slug in NEARBY[city["slug"]]:
        other = CITY_BY[slug]
        need = 6 - len(city["words"]) - len(role["words"])
        tail = (["open", other["words"][0].lower(), "page", "now"])[:need]
        if len(tail) < need:
            tail = (tail + ["now"])[:need]
        text = make_sentence(city["words"], role["words"], tail)
        if text:
            items.append(link_sentence(f"/{role['slug']}-recruiters-{slug}", text))
    for slug in role["related"]:
        other = ROLE_BY[slug]
        need = 6 - len(city["words"]) - len(role["words"])
        tail = (["link", other["words"][0], "pages", "now"])[:need]
        if len(tail) < need:
            tail = (tail + ["now"])[:need]
        text = make_sentence(city["words"], role["words"], tail)
        if text:
            href = f"/{slug}-recruiters-{city['slug']}"
            items.append(link_sentence(href, text))
    loc = LOC_PAGE[city["slug"]]
    need = 6 - len(city["words"]) - len(role["words"])
    tail = (["open", "location", "page", "now"])[:need]
    if len(tail) < need:
        tail = (tail + ["now"])[:need]
    text = make_sentence(city["words"], role["words"], tail)
    if text:
        items.append(link_sentence(loc, text))
    items.append(link_sentence("/salary-guide-2027", make_sentence(city["words"], role["words"], (["read", "the", "2026", "guide"])[:need] if len((["read", "the", "2026", "guide"])[:need])==need else (["read", "guide", "now", "too"])[:need]) or "Salary guide"))
    clean = []
    for bit in items:
        if bit and "Salary guide" != bit and ">Salary guide<" not in bit:
            clean.append(bit)
    return "<ul class=\"role-links\">" + "".join(clean) + "</ul>"


def body_html(page, updated_label, updated_iso):
    import role_city_facts as facts

    page["_related_html"] = related_html(page)
    body, faqs = facts.article_parts(page)
    normalized = []
    for question, answer in faqs:
        if isinstance(answer, str):
            normalized.append((question, [answer]))
        else:
            normalized.append((question, list(answer)))
    faq_html = ""
    if normalized:
        faq_html = "<h2>Common questions</h2>\n" + render_faq(normalized)
    return body + "\n" + faq_html, normalized


def pay_note(role):
    if role["pay"] is None:
        return "The 2026 salary guide does not list Financial Reporting Analyst as its own line. It does list FP&A / Financial Analyst at a $98.5K median desired base. That figure is from 805 questionnaires gathered January-October 2026. We do not invent a reporting-analyst median."
    extra = ""
    if role.get("pay_all_levels"):
        extra = " The guide says Audit (all levels), so this is not an audit-manager-only number."
    if role["slug"] == "cfo":
        extra = " The guide line combines CFO and VP of Finance, so the median covers both titles."
    if role["slug"] == "payroll":
        extra = " The guide does not split payroll specialist and payroll manager, so we do not invent a manager-only number."
    return f"On the Salary Guide 2026 page, the median desired base for {role['pay_name']} is {role['pay']}. The table is desired base salary, median, from 805 candidates (January-October 2026).{extra} We do not invent a range around that median."


def process_note(page):
    role = page["role"]
    city = page["city"]["name"] if page["kind"] == "city" else "metro Atlanta"
    if page["kind"] == "city" and page["city"]["slug"] == "remote":
        where = "for a remote seat"
    else:
        where = f"in {city}"
    return (
        f"Send the {role['name'].lower()} role {where} through the Get Started form. "
        "We invite people and screen them. Candidates can record an optional video intro. "
        "You can hire through Direct Hire, contract, or temp-to-hire. "
        "A free quote comes back through that form. We do not publish a fee on this page."
    )


def hero_html(page, updated_label, updated_iso):
    import role_city_facts as facts

    role = page["role"]
    city = page["city"]
    lead = facts.hero_lead(page)
    if page["kind"] == "index":
        eyebrow = "ACCOUNTING AND FINANCE ROLES"
        zip_val = ""
        title_val = ""
    elif page["kind"] == "hub":
        eyebrow = f"{role['name'].upper()} RECRUITERS"
        zip_val = "30303"
        title_val = role["search"]
    else:
        eyebrow = f"{role['name'].upper()} SEARCH · {city['name'].upper()}"
        zip_val = city["zip"]
        title_val = role["search"]
    if page["kind"] == "index":
        crumb = '<p class="role-crumb"><a href="/">Home</a> / Accounting and finance roles</p>'
    elif page["kind"] == "hub":
        crumb = f'<p class="role-crumb"><a href="/">Home</a> / <a href="/finance-recruiters">Finance recruiters</a> / {esc(role["name"])}</p>'
    else:
        crumb = f'<p class="role-crumb"><a href="/">Home</a> / <a href="/{role["slug"]}-recruiters">{esc(role["name"])} recruiters</a> / {esc(city["name"])}</p>'
    return f'''<section class="ctrl-hero">
  <div class="container">
    {crumb}
    <div class="ctrl-eyebrow">{esc(eyebrow)}</div>
    <h1>{esc(page["h1"])}</h1>
    <p class="role-lead">{esc(lead)}</p>
    <p class="role-updated" data-updated="{esc(updated_iso)}">Updated {esc(updated_label)}</p>
    <form class="ctrl-search" action="/opt-in.html" method="get">
      <div class="title-suggest">
        <label class="ctrl-field">
          <span>Job title:</span>
          <input id="ctrl-title" type="text" name="title" value="{esc(title_val)}" autocomplete="off">
        </label>
        <ul class="title-suggest-list" hidden></ul>
      </div>
      <label class="ctrl-field ctrl-zip">
        <span>ZIP:</span>
        <input id="ctrl-zip" type="text" name="zip" inputmode="numeric" autocomplete="postal-code" placeholder="30009" maxlength="10" value="{esc(zip_val)}">
      </label>
      <button type="submit" class="ctrl-go">Preview candidates</button>
    </form>
  </div>
</section>'''


def form_html(page):
    if page["kind"] == "index":
        role_val = ""
        loc_val = ""
    elif page["kind"] == "hub":
        role_val = page["role"]["name"]
        loc_val = "Metro Atlanta"
    else:
        role_val = page["role"]["name"]
        loc_val = "Remote" if page["city"]["slug"] == "remote" else f"{page['city']['name']}, GA"
    return f'''<section class="section" id="get-started">
  <div class="container" style="max-width:720px;">
    <div class="form-card">
      <h2>Get Started</h2>
      <p>Tell us the role, the city or remote pay state, and how you want to hire. We will send a free quote. We do not publish a fee.</p>
      <form data-human-check data-form="city-get-started" method="POST" novalidate>
        <div class="form-row">
          <div class="form-group"><label for="g-first">First name *</label><input type="text" id="g-first" name="first_name" class="form-control" required></div>
          <div class="form-group"><label for="g-last">Last name *</label><input type="text" id="g-last" name="last_name" class="form-control" required></div>
        </div>
        <div class="form-row">
          <div class="form-group"><label for="g-email">Work email *</label><input type="email" id="g-email" name="email" class="form-control" required></div>
          <div class="form-group"><label for="g-company">Company *</label><input type="text" id="g-company" name="company" class="form-control" required></div>
        </div>
        <div class="form-row">
          <div class="form-group"><label for="g-role">Role to fill *</label><input type="text" id="g-role" name="role_title" class="form-control" required value="{esc(role_val)}"></div>
          <div class="form-group"><label for="g-type">Hiring option</label><select id="g-type" name="hire_type" class="form-control"><option value="" selected>Select</option><option>Direct Hire</option><option>Contract / Interim</option><option>Temp-to-Hire</option><option>Not sure yet</option></select></div>
        </div>
        <input type="hidden" name="role" value="{esc(role_val)}">
        <input type="hidden" name="location" value="{esc(loc_val)}">
        <div class="form-group"><label for="g-notes">Anything else?</label><textarea id="g-notes" name="notes" class="form-control"></textarea></div>
        <button type="submit" class="btn btn-primary">Get Started</button>
        <div class="alert-success" style="display:none;margin-top:12px;">Thanks. A recruiter will be in touch.</div>
      </form>
    </div>
  </div>
</section>'''


def video_html():
    return '''<section class="ctrl-plain">
  <div class="container">
    <div class="ctrl-two">
      <video class="ctrl-video" controls playsinline preload="none" poster="/img/sfg-controller-notice-poster.jpg" width="1080" height="1920" aria-label="Your controller just gave notice. 26 seconds.">
        <source src="/img/sfg-controller-notice.mp4" type="video/mp4">
      </video>
      <div class="ctrl-give">
        <h2>Your controller just gave notice?</h2>
        <p>Watch the 26-second video, then get the free one-page checklist: what to lock down on day one, what to capture in week one, and how to hand off cleanly.</p>
        <a class="ctrl-dl" href="/downloads/controller-exit-checklist.pdf">Download the Free Checklist (PDF)</a>
      </div>
    </div>
  </div>
</section>'''


def schema_html(page, faqs):
    url = page["canonical"]
    crumbs = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
    ]
    if page["kind"] == "index":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "Finance recruiters", "item": url})
        service_name = "Accounting and finance recruiting by role"
        area = "Atlanta, GA"
    elif page["kind"] == "hub":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "Finance recruiters", "item": SITE + "/finance-recruiters"})
        crumbs.append({"@type": "ListItem", "position": 3, "name": page["role"]["name"] + " recruiters", "item": url})
        service_name = page["role"]["name"] + " recruiting in metro Atlanta"
        area = "Atlanta, GA"
    else:
        crumbs.append({"@type": "ListItem", "position": 2, "name": page["role"]["name"] + " recruiters", "item": SITE + "/" + page["role"]["slug"] + "-recruiters"})
        crumbs.append({"@type": "ListItem", "position": 3, "name": page["h1"], "item": url})
        service_name = page["role"]["name"] + " recruiting in " + page["city"]["name"]
        area = "United States" if page["city"]["slug"] == "remote" else page["city"]["name"] + ", GA"
    graph = [
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": page["title"],
            "description": page["meta"],
            "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": url + "#service"},
            "breadcrumb": {"@id": url + "#breadcrumb"},
        },
        {
            "@type": "Service",
            "@id": url + "#service",
            "name": service_name,
            "serviceType": "Finance and accounting recruiting",
            "areaServed": area,
            "provider": {"@id": SITE + "/#organization"},
            "url": url,
        },
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": crumbs,
        },
    ]
    if faqs:
        graph.append({
            "@type": "FAQPage",
            "@id": url + "#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": " ".join(a)},
                }
                for q, a in faqs
            ],
        })
    if is_position_page(page):
        related = [(ROLE_BY[slug]["name"] + " recruiters", f"{SITE}/{slug}-recruiters") for slug in page["role"]["related"]]
        graph.append({
            "@type": "ItemList",
            "@id": url + "#related",
            "name": "Related positions",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": name, "url": link}
                for i, (name, link) in enumerate(related, 1)
            ],
        })
    if page["kind"] == "city" and page["role"]["slug"] == "controller" and page["city"]["slug"] == "atlanta":
        graph.append({
            "@type": "VideoObject",
            "@id": url + "#video",
            "name": "Your controller just gave notice?",
            "description": "A 26-second video for employers whose controller just gave notice: what to lock down on day one, what to capture in week one, and how to hand off cleanly.",
            "thumbnailUrl": SITE + "/img/sfg-controller-notice-poster.jpg",
            "uploadDate": "2026-11-29",
            "duration": "PT26S",
            "contentUrl": SITE + "/img/sfg-controller-notice.mp4",
            "publisher": {
                "@type": "Organization",
                "name": "Staff Financial Group",
                "logo": {"@type": "ImageObject", "url": SITE + "/img/favicon-512.png"},
            },
        })
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def load_chrome():
    raw = subprocess.check_output(
        ["git", "show", "origin/main:controller-recruiters-atlanta.html"],
        cwd=ROOT,
        text=True,
    )
    nav = raw[raw.find("<nav"): raw.find("</nav>") + 6]
    footer = raw[raw.find("<footer>"): raw.find("</footer>") + 9]
    nav = nav.replace(EMDASH, " - ")
    footer = footer.replace(EMDASH, " - ")
    nav = nav.replace('alt=""', 'alt="Staff Financial Group"')
    footer = footer.replace('alt=""', 'alt="Staff Financial Group"')
    footer = re.sub(
        r'\s*<li><a href="tel:\+14042500790">404-250-0790</a></li>\s*<li><a href="tel:\+16787775627">678-777-5627</a></li>',
        "\n          " + FOOTER_PHONES,
        footer,
        count=1,
    )
    replacements = {
        "Controller &amp; Accounting Manager": "/controller-recruiters",
        "CFO &amp; VP Finance": "/cfo-recruiters",
        "Senior &amp; Staff Accountant": "/senior-accountant-recruiters",
        "Senior & Staff Accountant": "/senior-accountant-recruiters",
        "Financial Analyst &amp; FP&amp;A": "/financial-analyst-recruiters",
        "Tax Manager &amp; Tax Analyst": "/tax-manager-recruiters",
        "Internal Audit &amp; Compliance": "/audit-manager-recruiters",
        "Payroll Manager": "/payroll-recruiters",
    }
    for label, href in replacements.items():
        nav = re.sub(r'href="[^"]*">' + re.escape(label), f'href="{href}">{label}', nav)
    if 'href="/finance-recruiters"' not in footer:
        footer = footer.replace(
            "Locations We Serve</a></li>",
            'Locations We Serve</a></li>\n          <li><a href="/finance-recruiters">Finance Recruiters</a></li>',
            1,
        )
    # Root-relative asset and page links for pages that live at the site root.
    nav = nav.replace('href="index.html"', 'href="/"')
    footer = footer.replace('href="index.html"', 'href="/"')
    for name in (
        "services.html", "about.html", "tax-talent.html", "temps.html", "opt-in.html",
        "salary-guide.html", "atlanta-hiring-trends.html", "candidates.html",
        "contact.html", "accounting-recruiters/",
    ):
        nav = nav.replace(f'href="{name}"', f'href="/{name}"')
        footer = footer.replace(f'href="{name}"', f'href="/{name}"')
    # salary-guide.html only forwards to the 2027 guide (noindex), so link the guide itself.
    nav = nav.replace('href="/salary-guide.html"', 'href="/salary-guide-2027"')
    footer = footer.replace('href="/salary-guide.html"', 'href="/salary-guide-2027"')
    nav = nav.replace('src="img/', 'src="/img/')
    footer = footer.replace('src="img/', 'src="/img/')
    return nav, footer


HEAD_START = """<!DOCTYPE html>
<html lang="en">
<head>
  <script>/* SFG_DOMAIN_REDIRECT_v1: stafffinancialgroup.com serves these pages but isn't on the human-check key; send visitors to the same page on stafffinancial.com */ if (/(^|\\.)stafffinancialgroup\\.com$/i.test(location.hostname)) location.replace('https://www.stafffinancial.com' + location.pathname + location.search + location.hash);</script>
  <script>/* Clean canonical path. .html and the trailing slash are the same file on this static host, so send those views to the extensionless URL. Real 301s belong in the Render dashboard. */ (function(){var p=location.pathname;if(/\\.html$/i.test(p)||(/\\/$/.test(p)&&p.length>1)){var c=p.replace(/\\.html$/i,"").replace(/\\/+$/,"");if(c&&c!==p)location.replace(c+location.search+location.hash);}})();</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-KVWZ3K2PJ8"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-KVWZ3K2PJ8');
  </script>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
  <link rel="apple-touch-icon" href="/img/favicon-180.png">
"""


def render_page(page, nav, footer, updated_label, updated_iso):
    body, faqs = body_html(page, updated_label, updated_iso)
    video = ""
    if page["kind"] == "city" and page["role"]["slug"] == "controller" and page["city"]["slug"] == "atlanta":
        video = video_html()
    og_image = SITE + "/img/sfg-controller-notice-poster.jpg" if video else SITE + "/img/favicon-512.png"
    doc = f"""{HEAD_START}  <title>{esc(page["title"])}</title>
  <meta name="description" content="{esc(page["meta"])}">
  <link rel="canonical" href="{esc(page["canonical"])}">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Staff Financial Group">
  <meta property="og:title" content="{esc(page["title"])}">
  <meta property="og:description" content="{esc(page["meta"])}">
  <meta property="og:url" content="{esc(page["canonical"])}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(page["title"])}">
  <meta name="twitter:description" content="{esc(page["meta"])}">
  <meta name="twitter:image" content="{og_image}">
  <meta name="theme-color" content="#0c1f47">
  {schema_html(page, faqs)}
  <link rel="stylesheet" href="/css/styles.css">
  <link rel="stylesheet" href="/css/role-city.css">
</head>
<body>
{nav}
<main id="role-city-main">
{hero_html(page, updated_label, updated_iso)}
{render_widget(page)}
<section class="role-body">
  <div class="container">
{body}
  </div>
</section>
{video}
{form_html(page)}
</main>
{footer}
<script src="/js/human-check.js" defer></script>
<script src="/js/controller-search.js" defer></script>
<script src="/js/main.js" defer></script>
</body>
</html>
"""
    return doc


def forwarder_html(page):
    target = "/" + page["slug"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <script>/* SFG_DOMAIN_REDIRECT_v1 */ if (/(^|\\.)stafffinancialgroup\\.com$/i.test(location.hostname)) location.replace('https://www.stafffinancial.com' + location.pathname + location.search + location.hash);</script>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page["title"])}</title>
  <link rel="canonical" href="{esc(page["canonical"])}">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url={esc(target)}">
  <script>location.replace("{target}" + location.search + location.hash);</script>
</head>
<body>
  <p><a href="{esc(target)}">{esc(page["h1"])}</a></p>
</body>
</html>
"""


def write_forwarders(pages):
    """Do not add slug/index.html next to slug.html.

    On a static file server the folder wins, so /slug 301s to /slug/ and the
    canonical page becomes the noindex forwarder. Alternate URLs are handled
    by the canonical tag, a same-file path replace, and Render dashboard 301s.
    """
    slugs = {page["slug"] for page in pages}
    for slug in slugs:
        folder = ROOT / slug
        index = folder / "index.html"
        if index.is_file():
            index.unlink()
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()


CITY_MASK = (
    "peachtree corners",
    "sandy springs",
    "johns creek",
    "alpharetta",
    "marietta",
    "buckhead",
    "midtown",
    "duluth",
    "perimeter",
    "windward",
    "atlanta",
    "remote",
)


def main_text(path):
    raw = Path(path).read_text()
    match = re.search(r'<main id="role-city-main">(.*)</main>', raw, re.S)
    chunk = match.group(1) if match else raw
    chunk = re.sub(r"<script[\s\S]*?</script>", " ", chunk, flags=re.I)
    chunk = re.sub(r"<style[\s\S]*?</style>", " ", chunk, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", chunk)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    for name in CITY_MASK:
        text = text.replace(name, "city")
    return text


def article_text(path):
    raw = Path(path).read_text()
    match = re.search(r'<section class="role-body">(.*)</section>', raw, re.S)
    chunk = match.group(1) if match else ""
    text = re.sub(r"<[^>]+>", " ", chunk)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def shingles(text):
    ws = toks(text)
    return set(tuple(ws[i : i + 6]) for i in range(len(ws) - 5))


def overlap_report(pages):
    grams = {}
    words = {}
    article_words = {}
    role_of = {}
    for page in pages:
        path = ROOT / f"{page['slug']}.html"
        text = main_text(path)
        grams[page["slug"]] = shingles(text)
        words[page["slug"]] = len(toks(text))
        article_words[page["slug"]] = len(toks(article_text(path)))
        role_of[page["slug"]] = page["role"]["slug"] if page.get("role") else ""
    worst = (0.0, "", "")
    over = []
    same_role = []
    slugs = [p["slug"] for p in pages]
    for i, a in enumerate(slugs):
        for b in slugs[i + 1 :]:
            ga, gb = grams[a], grams[b]
            if not ga or not gb:
                continue
            shared = len(ga & gb)
            ratio = shared / min(len(ga), len(gb))
            if ratio > worst[0]:
                worst = (ratio, a, b)
            if ratio >= 0.50:
                over.append((ratio, a, b, shared))
            if role_of[a] and role_of[a] == role_of[b]:
                same_role.append(ratio)
    same_role.sort()
    if same_role:
        median = same_role[len(same_role) // 2]
        print(
            f"same-role placeholder similarity median {median*100:.1f}% "
            f"max {same_role[-1]*100:.1f}% pairs {len(same_role)}"
        )
    return worst, over, words, article_words


def forbid_scan(pages):
    bad = []
    pattern = re.compile(r"\b(permanent|blind\w*|scout)\b|\u2014", re.I)
    for page in pages:
        path = ROOT / f"{page['slug']}.html"
        if not path.is_file():
            bad.append((page["slug"], ["missing"]))
            continue
        text = path.read_text()
        hits = pattern.findall(text)
        if hits:
            bad.append((str(path.relative_to(ROOT)), sorted(set(hits))))
    return bad


def sitemap_entries():
    tree = ET.parse(ROOT / "sitemap.xml")
    root = tree.getroot()
    ns = {"sm": SITEMAP_NS}
    entries = []
    for url in root.findall("sm:url", ns):
        loc = url.find("sm:loc", ns).text.strip()
        if loc.endswith("/controller-recruiters-atlanta.html"):
            continue
        item = {"loc": loc}
        for tag in ("lastmod", "changefreq", "priority"):
            node = url.find(f"sm:{tag}", ns)
            if node is not None and node.text:
                item[tag] = node.text.strip()
        entries.append(item)
    return entries


def write_sitemap(entries):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{SITEMAP_NS}">']
    for item in entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{item['loc']}</loc>")
        if item.get("lastmod"):
            lines.append(f"    <lastmod>{item['lastmod']}</lastmod>")
        if item.get("changefreq"):
            lines.append(f"    <changefreq>{item['changefreq']}</changefreq>")
        if item.get("priority"):
            lines.append(f"    <priority>{item['priority']}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n")


def upsert_sitemap(pages, iso, only_slugs=None):
    entries = sitemap_entries()
    by_loc = {item["loc"]: item for item in entries}
    for page in pages:
        if only_slugs is not None and page["slug"] not in only_slugs:
            continue
        loc = page["canonical"]
        if page["kind"] in ("index", "hub") or (page["city"] and page["city"]["slug"] == "atlanta"):
            priority = "0.8"
        else:
            priority = "0.7"
        current = by_loc.get(loc)
        if current is None:
            current = {"loc": loc, "changefreq": "monthly", "priority": priority, "lastmod": iso}
            entries.append(current)
            by_loc[loc] = current
        else:
            current["lastmod"] = iso
            current["changefreq"] = current.get("changefreq") or "monthly"
            current["priority"] = priority
    write_sitemap(entries)


def bump_updated(path, label, iso):
    text = path.read_text()
    new = f'<p class="role-updated" data-updated="{iso}">Updated {label}</p>'
    text2, n = UPDATED_RE.subn(new, text, count=1)
    if n != 1:
        raise SystemExit(f"missing updated line in {path}")
    path.write_text(text2)


def patch_nav_files():
    replacements = {
        "Controller &amp; Accounting Manager": "/controller-recruiters",
        "CFO &amp; VP Finance": "/cfo-recruiters",
        "Senior &amp; Staff Accountant": "/senior-accountant-recruiters",
        "Senior & Staff Accountant": "/senior-accountant-recruiters",
        "Financial Analyst &amp; FP&amp;A": "/financial-analyst-recruiters",
        "Tax Manager &amp; Tax Analyst": "/tax-manager-recruiters",
        "Internal Audit &amp; Compliance": "/audit-manager-recruiters",
        "Payroll Manager": "/payroll-recruiters",
    }
    for path in ROOT.rglob("*.html"):
        if path.parent.name in {p["slug"] for p in all_pages()} and path.name == "index.html":
            continue
        text = path.read_text()
        orig = text
        for label, href in replacements.items():
            text = re.sub(r'href="[^"]*">' + re.escape(label), f'href="{href}">{label}', text)
        if "Locations We Serve</a></li>" in text and 'href="/finance-recruiters"' not in text and "finance-recruiters" not in text:
            text = text.replace(
                "Locations We Serve</a></li>",
                'Locations We Serve</a></li>\n          <li><a href="/finance-recruiters">Finance Recruiters</a></li>',
                1,
            )
        if text != orig:
            path.write_text(text)


def patch_services():
    path = ROOT / "services.html"
    text = path.read_text()
    marker = "<!-- role-city-index -->"
    if marker in text:
        return
    insert = marker + '\n    <p>Each role also has city pages for Atlanta, Alpharetta, Marietta, Sandy Springs, Buckhead, Johns Creek, and remote work. Start at <a href="/finance-recruiters">finance recruiters by role</a>.</p>\n'
    needle = '<h2 class="section-title">Six Ways We Help You Hire</h2>'
    if needle not in text:
        return
    text = text.replace(needle, needle + "\n" + insert, 1)
    path.write_text(text)


def location_intro(slug, filename):
    lines = {
        "alpharetta": "Alpharetta role pages for the jobs we fill along GA-400:",
        "marietta": "Marietta role pages for the jobs we fill in Cobb:",
        "sandy-springs": "Sandy Springs role pages for Perimeter and hospital finance seats:",
        "buckhead": "Buckhead role pages for Peachtree finance seats:",
        "johns-creek": "Johns Creek role pages for smaller north Fulton finance teams:",
        "remote": "Remote role pages for people who work from home:",
        "atlanta": "These Atlanta role pages cover the metro jobs we fill most:",
    }
    key = PHASE1_FILE.get(filename, "atlanta")
    if filename == "index.html":
        return "Role pages for controllers, CFOs, accountants, payroll, tax, audit, and analysts are listed by city."
    return lines.get(key, lines["atlanta"])


def patch_locations():
    folder = ROOT / "accounting-recruiters"
    for path in folder.glob("*.html"):
        text = path.read_text()
        if "<!-- role-city-links -->" in text:
            continue
        city_slug = PHASE1_FILE.get(path.name, "atlanta")
        items = []
        for role in ROLES:
            href = f"/{role['slug']}-recruiters-{city_slug}"
            label = f"{role['name']} in {CITY_BY[city_slug]['name']}"
            items.append(f'<li><a href="{href}">{html.escape(label)}</a></li>')
        block = (
            "<!-- role-city-links -->\n"
            f"<h2 class=\"section-title\">Role pages</h2>\n<p>{html.escape(location_intro(city_slug, path.name))}</p>\n<ul>\n"
            + "\n".join(items)
            + '\n</ul>\n<p><a href="/finance-recruiters">All finance recruiter roles</a></p>\n'
        )
        needle = '<div class="form-card" id="get-started">'
        if needle in text:
            text = text.replace(needle, block + needle, 1)
        elif path.name == "index.html":
            text = text.replace(
                "</section>\n</main>",
                block + "</section>\n</main>",
                1,
            )
        else:
            continue
        path.write_text(text)
    index = folder / "index.html"
    text = index.read_text()
    if "<!-- role-city-links -->" not in text:
        block = (
            "<!-- role-city-links -->\n<p>Role pages for controllers, CFOs, accountants, payroll, tax, audit, and analysts are on "
            '<a href="/finance-recruiters">finance recruiters by role</a>. Atlanta role pages are linked from each city page.</p>\n'
        )
        text = text.replace("</section>\n</main>", block + "</section>\n</main>", 1)
        index.write_text(text)


def patch_llms(pages):
    path = ROOT / "llms.txt"
    text = path.read_text()
    marker = "## Role and city pages"
    block = [marker, "Role hubs and city pages. Canonical URLs have no .html suffix and no trailing slash."]
    block.append(f"- [Accounting and finance recruiters by role]({SITE}/finance-recruiters)")
    for role in ROLES:
        block.append(f"- [{role['name']} recruiters]({SITE}/{role['slug']}-recruiters)")
        if role.get("hub_only"):
            continue
        for city in CITIES:
            place = "remote roles" if city["slug"] == "remote" else city["name"]
            block.append(
                f"- [{role['name']} recruiters in {place}]({SITE}/{role['slug']}-recruiters-{city['slug']})"
            )
    block.append("")
    chunk = "\n".join(block)
    if marker in text:
        text = re.sub(r"## Role and city pages[\s\S]*\Z", chunk, text)
    else:
        if not text.endswith("\n"):
            text += "\n"
        text += "\n" + chunk
    path.write_text(text)


def ensure_indexnow_key():
    key_file = ROOT / "scripts" / "indexnow.key"
    if key_file.exists():
        key = key_file.read_text().strip()
    else:
        import secrets
        key = secrets.token_hex(16)
        key_file.write_text(key + "\n")
    public = ROOT / f"{key}.txt"
    public.write_text(key + "\n")
    return key


def ping_indexnow(urls, key):
    if not urls:
        return
    body = json.dumps({
        "host": "www.stafffinancial.com",
        "key": key,
        "keyLocation": f"{SITE}/{key}.txt",
        "urlList": urls,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            print(f"IndexNow {res.status} for {len(urls)} urls")
    except Exception as exc:  # noqa: BLE001
        print(f"IndexNow ping failed: {exc}", file=sys.stderr)


def refresh_cards(pages, label, iso, ping):
    changed = []
    for page in pages:
        path = ROOT / f"{page['slug']}.html"
        if not path.exists():
            raise SystemExit(f"missing {path}; run --full first")
        text = path.read_text()
        match = WIDGET_RE.search(text)
        if not match:
            raise SystemExit(f"missing widget marker in {path}")
        old_sig = match.group(0).split("-->", 1)[0].split(":", 1)[1].strip()
        old_html = match.group(0)
        had_cards = 'class="talent-card"' in old_html
        if page.get("fetch_failed") or (not page.get("cards") and had_cards):
            print(f"keep existing cards {page['slug']}")
            continue
        new_html = render_widget(page)
        new_sig = new_html.split("-->", 1)[0].split(":", 1)[1].strip()
        if old_sig == new_sig:
            continue
        if not page.get("cards") and had_cards:
            print(f"refuse empty card write {page['slug']}")
            continue
        text = WIDGET_RE.sub(new_html, text, count=1)
        path.write_text(text)
        bump_updated(path, label, iso)
        changed.append(page["slug"])
        print(f"cards changed {page['slug']}")
    if changed:
        upsert_sitemap(pages, iso, only_slugs=set(changed))
    # Ping only when this run is explicitly after a live deploy.
    if ping and changed:
        key = ensure_indexnow_key()
        ping_indexnow([f"{SITE}/{slug}" for slug in changed], key)
    print(f"card refresh changed {len(changed)} pages")
    return changed


def full_build(pages, label, iso):
    nav, footer = load_chrome()
    for page in pages:
        doc = render_page(page, nav, footer, label, iso)
        path = ROOT / f"{page['slug']}.html"
        if page.get("_preserve_cards") and path.exists():
            old = path.read_text()
            match = WIDGET_RE.search(old)
            if match and 'class="talent-card"' in match.group(0):
                saved = match.group(0)

                def _keep(_match, saved=saved):
                    return saved

                doc = WIDGET_RE.sub(_keep, doc, count=1)
                print(f"kept old cards {page['slug']}")
        elif not page.get("cards") and path.exists() and 'class="talent-card"' in path.read_text():
            # A finished search that truly returned no matching titles is written as-is.
            # A failed fetch is marked _preserve_cards above and keeps the previous cards.
            pass
        path.write_text(doc)
    write_forwarders(pages)
    upsert_sitemap(pages, iso)
    patch_nav_files()
    patch_services()
    patch_locations()
    patch_llms(pages)
    # HELD_ROLES_v1: the audit manager and financial reporting analyst pages stay off the
    # site. Delete them and every link, sitemap entry and llms.txt line that points at them.
    scrub_held_roles(ROOT)
    pages = [p for p in pages if not is_held_slug(p["slug"])]
    # POSITIONS_WE_PLACE_v1: put back the menu links, footer column and hub list that
    # scripts/build_positions.py adds, since the pages above were rewritten from origin/main.
    import build_positions
    build_positions.patch_site()
    ensure_indexnow_key()
    worst, over, words, article_words = overlap_report(pages)
    counts = sorted(words.values())
    article_counts = sorted(article_words.values())
    print(f"pages {len(pages)} main-words min {counts[0]} median {counts[len(counts)//2]} max {counts[-1]}")
    print(
        f"article-words min {article_counts[0]} median {article_counts[len(article_counts)//2]} "
        f"max {article_counts[-1]}"
    )
    print(f"max placeholder similarity {worst[0]*100:.2f}% {worst[1]} vs {worst[2]}")
    bad = forbid_scan(pages)
    if bad:
        print("forbidden wording", bad[:10])
        raise SystemExit(1)
    if over:
        print("pairs at or above 50%:")
        for row in sorted(over, reverse=True)[:15]:
            print(f"  {row[0]*100:.1f}% {row[1]} vs {row[2]} shared {row[3]}")
        raise SystemExit(1)


def positions_build(pages, label, iso):
    """--positions: write only the hub-only position pages, then the links to them.

    POSITIONS_WE_PLACE_v1. No API calls and no other role page is rewritten. Held roles
    (scripts/held_roles.py) are skipped. A page keeps its "Updated" date while its content
    is unchanged, and files are written only when they change, so a rerun changes no files.
    """
    import build_positions
    from held_roles import scrub_html

    nav, footer = load_chrome()
    written = []
    for page in pages:
        if not is_position_page(page) or is_held_slug(page["slug"]):
            continue
        path = ROOT / f"{page['slug']}.html"
        old = path.read_text(encoding="utf-8") if path.exists() else None
        label_i, iso_i = label, iso
        if old:
            m = re.search(r'data-updated="(\d{4}-\d\d-\d\d)">Updated ([^<]+)<', old)
            if m:
                iso_i, label_i = m.group(1), m.group(2)
        doc = render_page(page, nav, footer, label_i, iso_i)
        doc = scrub_html(build_positions.patch_footer(build_positions.patch_menu(doc)))
        if old is not None and old != doc and (label_i, iso_i) != (label, iso):
            # The content changed, so the page gets today's date.
            doc = UPDATED_RE.sub(f'<p class="role-updated" data-updated="{iso}">Updated {label}</p>', doc, count=1)
        if doc != old:
            path.write_text(doc, encoding="utf-8")
            written.append(page["slug"])
    print("position pages written:", written or "none")
    scrub_held_roles(ROOT)
    build_positions.main()


def today():
    now = datetime.now(ZoneInfo("America/New_York"))
    label = now.strftime("%B") + f" {now.day}, " + now.strftime("%Y")
    return label, now.strftime("%Y-%m-%d")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--cards", action="store_true")
    parser.add_argument("--no-ping", action="store_true")
    parser.add_argument("--ping-after-deploy", action="store_true",
                        help="Ping IndexNow. Use only after the deploy is live.")
    parser.add_argument("--skip-fetch", action="store_true")
    parser.add_argument("--use-cache", action="store_true")
    parser.add_argument("--cache", default="/tmp/sfg-role-city-cache.json")
    parser.add_argument("--positions", action="store_true",
                        help="Write only the hub-only position pages (POSITIONS_WE_PLACE_v1). No API calls.")
    args = parser.parse_args()
    pages = all_pages()
    label, iso = today()
    # POSITIONS_WE_PLACE_v1: position hubs are always live search only; they never fetch or count.
    for page in pages:
        if is_position_page(page):
            make_live_only(page)
    if args.positions:
        positions_build(pages, label, iso)
        return
    if not args.full and not args.cards:
        args.cards = True
    position_pages = [p for p in pages if is_position_page(p)]
    pages = [p for p in pages if not is_position_page(p)]
    import role_city_facts as facts

    if facts.CACHE.exists():
        store = facts.load_store()
        for page in pages:
            role = page.get("role")
            blob = store.get(role["slug"]) if role else {"complete": True}
            if role and not (blob or {}).get("complete"):
                page["_preserve_cards"] = True
            facts.attach(page, store)
    elif args.skip_fetch:
        for page in pages:
            page["cards"] = []
            page["skills"] = []
    else:
        gather_api(pages, args.cache, args.use_cache)
    if args.full:
        full_build(pages + position_pages, label, iso)
        return
    refresh_cards(pages, label, iso, ping=args.ping_after_deploy)


if __name__ == "__main__":
    main()

# SHORT_TITLES_v1: keep the titles this build writes short enough for Google
if __name__ == "__main__":
    import pathlib, subprocess, sys
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("short_titles.py")), str(pathlib.Path(__file__).resolve().parents[1])], check=True)
