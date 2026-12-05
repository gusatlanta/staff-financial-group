"""Aggregate the public metro candidate search and describe only those facts.

Source: GET https://100xrecruiting.com/api/public/candidates/search
        ?metro=atlanta&af=1&per=100&page=&title=
The same read the hire-talent page uses. Rows are stored without ids,
resume URLs, or salary. Education is not in this payload, so pages do not
state education. Salary came back blank, so pages do not state pay.
"""

from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/sfg-metro-candidates.json")

# Titles from the successful "Financial Reporting" response earlier in this
# build. A later retry of that call returned 502, so locations were not saved.
BROADER_REPORTING_TITLES = [
    "Financial Systems & Reporting Controller",
    "Financial Reporting Senior Associate",
    "Associate Financial Reporting",
    "Head of Sec & Gaap Financial Reporting",
]

ALLOW = {
    "staff-accountant": r"\b(staff accountant|junior accountant|accountant i)\b",
    "senior-accountant": r"\b(senior accountant|sr\.? accountant)\b",
    "accounting-manager": r"\b(accounting manager|manager of accounting)\b",
    "bookkeeper": r"\bbookkeeper\b",
    "payroll": r"\bpayroll\b",
    "controller": r"\b(controller|assistant controller|asst\.? controller)\b",
    "cfo": r"\b(cfo|chief financial|interim cfo|vp of finance|vp finance|vice president of finance)\b",
    "tax-manager": r"\btax manager\b",
    "audit-manager": r"\b(audit manager|internal audit manager|assurance manager)\b",
    "financial-reporting-analyst": r"\b(financial reporting analyst|reporting analyst|sec reporting)\b",
    "financial-analyst": r"\b(financial analyst|fp&a|fp and a)\b",
}
DROP_TITLE = re.compile(
    r"\b(fleet|depot|key holder|sergeant|immigration|campus operations|"
    r"baker|barista|nurse|driver|warehouse|retail|intern|student)\b",
    re.I,
)
JUNK_SKILL = re.compile(
    r"\b(baking|beta alpha psi|cpr|first aid|culinary|barista|yoga|welding|cdl)\b",
    re.I,
)
CERT = re.compile(r"\b(CPA|CMA|CIA|CFA|CFE|CISA|CPIM)\b")
CITY_KEYS = {
    "atlanta": "atlanta",
    "alpharetta": "alpharetta",
    "marietta": "marietta",
    "sandy-springs": "sandy springs",
    "buckhead": "buckhead",
    "johns-creek": "johns creek",
}
THIN = 8


def esc(text):
    return html.escape(text, quote=True)


def load_store():
    if not CACHE.exists():
        raise SystemExit(f"missing {CACHE}; fetch metro candidates first")
    return json.loads(CACHE.read_text())


def normalize_title(title):
    title = " ".join(str(title).split())
    if re.search(r"consultant\s*\(\s*interim\s+cfo\b", title, re.I):
        return "Interim CFO"
    title = re.sub(r"\s+[@|]\s+.+$", "", title)
    title = re.sub(r"\s+-\s+.+$", "", title)
    title = re.sub(r"\s+\b(at|with)\b\s+.+$", "", title, flags=re.I)
    title = title.strip(" -")
    if title.count("(") != title.count(")"):
        return ""
    return title


def title_ok(slug, title):
    if not title or DROP_TITLE.search(title):
        return False
    if re.search(r"\b(scout|blind|permanent)\b", title, re.I):
        return False
    if slug == "staff-accountant" and re.search(r"\b(senior|manager|controller|cfo)\b", title, re.I):
        return False
    if slug == "financial-analyst" and re.search(r"\breporting\b", title, re.I):
        return False
    if slug == "financial-reporting-analyst" and not re.search(r"\breporting\b", title, re.I):
        return False
    pattern = ALLOW.get(slug)
    if pattern and not re.search(pattern, title, re.I):
        return False
    return True


def clean_skill(skill):
    skill = " ".join(str(skill).split())
    if not skill or len(skill) > 40:
        return ""
    if JUNK_SKILL.search(skill) or re.search(r"\b(scout|blind|permanent)\b", skill, re.I):
        return ""
    low = skill.lower()
    if any(bad in low for bad in ("university", "college", " inc", " llc", "school")):
        return ""
    return skill


def merge_counts(pairs, minimum):
    buckets = {}
    display = {}
    for name, count in pairs:
        key = name.strip().lower()
        if not key:
            continue
        buckets[key] = buckets.get(key, 0) + count
        current = display.get(key, name.strip())
        if name.strip()[:1].isupper() and not current[:1].isupper():
            display[key] = name.strip()
        elif key not in display:
            display[key] = name.strip()
    ranked = [(display[key], buckets[key]) for key in buckets if buckets[key] >= minimum]
    ranked.sort(key=lambda item: (-item[1], item[0].lower()))
    return ranked


def location_hit(city_slug, location):
    text = " ".join(str(location).lower().replace(",", " ").split())
    needle = CITY_KEYS.get(city_slug)
    if not needle:
        return False
    if needle not in text:
        return False
    if city_slug == "atlanta" and "metropolitan" in text:
        return False
    return True


def median_pair(values):
    if len(values) < 8:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return (ordered[mid], None)
    return (ordered[mid - 1], ordered[mid])


def kept_rows(store, slug):
    blob = store.get(slug) or {}
    rows = []
    for row in blob.get("results") or []:
        title = normalize_title(row.get("title") or "")
        if not title_ok(slug, title):
            continue
        skills = []
        for skill in row.get("skills") or []:
            cleaned = clean_skill(skill)
            if cleaned and cleaned not in skills:
                skills.append(cleaned)
        systems = []
        for system in row.get("systems") or []:
            cleaned = " ".join(str(system).split())
            if cleaned and not JUNK_SKILL.search(cleaned) and cleaned not in systems:
                systems.append(cleaned)
        years = row.get("years")
        if not isinstance(years, (int, float)) or years <= 0:
            years = None
        else:
            years = int(round(years))
        rows.append(
            {
                "title": title,
                "location": " ".join(str(row.get("location") or "").split()),
                "years": years,
                "skills": skills,
                "systems": systems,
                "work_mode": str(row.get("work_mode") or "").lower(),
                "available_temp": bool(row.get("available_temp")),
            }
        )
    return rows, blob.get("total"), blob.get("query") or ""


def summarize(rows):
    titles = Counter(row["title"] for row in rows)
    skill_pairs = []
    system_pairs = []
    certs = Counter()
    areas = Counter()
    years = []
    skill_profiles = 0
    system_profiles = 0
    remote_n = 0
    temp_n = 0
    for row in rows:
        if row["skills"]:
            skill_profiles += 1
            skill_pairs.extend((skill, 1) for skill in row["skills"])
            for skill in row["skills"]:
                for cert in CERT.findall(skill):
                    certs[cert.upper()] += 1
        if row["systems"]:
            system_profiles += 1
            system_pairs.extend((system, 1) for system in row["systems"])
            for system in row["systems"]:
                for cert in CERT.findall(system):
                    certs[cert.upper()] += 1
        if row["location"]:
            areas[row["location"]] += 1
        if row["years"]:
            years.append(row["years"])
        if row["work_mode"] == "remote":
            remote_n += 1
        if row["available_temp"]:
            temp_n += 1
    return {
        "matched": len(rows),
        "titles": titles.most_common(5),
        "skills": merge_counts(skill_pairs, 2)[:6],
        "skill_profiles": skill_profiles,
        "software": merge_counts(system_pairs, 2)[:6],
        "system_profiles": system_profiles,
        "certs": [(name, count) for name, count in certs.most_common() if count >= 2],
        "areas": areas.most_common(6),
        "area_count": len(areas),
        "years_n": len(years),
        "years_mid": median_pair(years),
        "remote_n": remote_n,
        "temp_n": temp_n,
    }


def split_location(location):
    if "," in location:
        city, state = location.rsplit(",", 1)
        city = city.strip()
        state = state.strip()
        if city.islower() or city.isupper():
            city = city.title()
        return city, state.upper()
    text = location.strip()
    if text.islower() or text.isupper():
        text = text.title()
    return text, ""


def to_cards(rows):
    cards = []
    for row in rows[:9]:
        city, state = split_location(row["location"])
        cards.append(
            {
                "ref": "",
                "title": row["title"],
                "city": city,
                "state": state,
                "years": row["years"],
                "skills": row["skills"][:6],
            }
        )
    return cards


def sample_for(rows, city_slug):
    """Return rows, mode, city_count.

    mode is 'city', 'remote', or 'metro'.
    """
    if city_slug == "remote":
        flagged = [row for row in rows if row["work_mode"] == "remote"]
        if len(flagged) >= THIN:
            return flagged, "remote", len(flagged)
        return rows, "metro", len(flagged)
    local = [row for row in rows if location_hit(city_slug, row["location"])]
    if len(local) >= THIN:
        return local, "city", len(local)
    return rows, "metro", len(local)


def facts_for_role(store, slug):
    rows, api_total, query = kept_rows(store, slug)
    return {
        "rows": rows,
        "api_total": api_total,
        "query": query,
        "metro": summarize(rows),
    }


def attach(page, store):
    kind = page["kind"]
    if kind == "index":
        mix = []
        counts = []
        for slug, blob in facts_cache(store).items():
            counts.append((slug, blob["metro"]["matched"], blob["api_total"], blob["query"]))
            for row in blob["rows"][:1]:
                mix.append(row)
        page["facts"] = {"index_counts": counts, "metro": None}
        page["cards"] = to_cards(mix[:9])
        page["skills"] = []
        page["sample_note"] = "Cards on this directory are one profile from each role search in metro Atlanta."
        page["remote_label"] = False
        page["used_hub_cards"] = False
        return
    role_slug = page["role"]["slug"]
    blob = facts_cache(store)[role_slug]
    city_slug = "hub" if kind == "hub" else page["city"]["slug"]
    if city_slug == "hub":
        rows, mode, city_n = blob["rows"], "metro", blob["metro"]["matched"]
    else:
        rows, mode, city_n = sample_for(blob["rows"], city_slug)
    stats = summarize(rows) if mode != "metro" or city_slug == "hub" else blob["metro"]
    if mode == "metro" and city_slug != "hub":
        stats = blob["metro"]
    page["facts"] = {
        "stats": stats,
        "mode": mode,
        "city_n": city_n,
        "metro_n": blob["metro"]["matched"],
        "api_total": blob["api_total"],
        "query": blob["query"],
        "remote_n": blob["metro"]["remote_n"],
    }
    page["cards"] = to_cards(rows)
    page["skills"] = [name for name, _count in blob["metro"]["skills"]][:16]
    page["remote_label"] = mode == "remote"
    page["used_hub_cards"] = mode == "metro" and city_slug not in ("hub",)
    page["sample_note"] = sample_note(page)
    if kind == "city" and mode == "metro":
        # FINISH_HELD_ROLE_PAGES_v1 (Gus 11-29): no profile of its own for this city, so no
        # copied metro cards and no stats section. The live search fills the grid.
        page["cards"] = []
        page["live_only"] = True
        page["used_hub_cards"] = False
        page["remote_label"] = False
        page["sample_note"] = None


_CACHE = {}


def facts_cache(store):
    if _CACHE.get("id") == id(store) and _CACHE.get("data"):
        return _CACHE["data"]
    data = {slug: facts_for_role(store, slug) for slug in ALLOW}
    _CACHE["id"] = id(store)
    _CACHE["data"] = data
    return data


def sample_note(page):
    role = page["role"]["plural"]
    one = page["role"]["name"].lower()
    facts = page["facts"]
    metro_n = facts["metro_n"]
    city_n = facts["city_n"]
    if page["kind"] == "hub":
        return f"Cards are the metro Atlanta search for {role}. {metro_n} profiles matched the title."
    city = page["city"]["name"]
    if page["city"]["slug"] == "remote":
        if facts["mode"] == "remote":
            return f"These {city_n} {role} have work mode set to remote."
        return (
            f"{facts['remote_n']} {role} have work mode set to remote. "
            f"That is too few to stand alone, so these cards are the metro Atlanta search ({metro_n} matching profiles)."
        )
    if facts["mode"] == "city":
        return f"{city_n} of {metro_n} matching {role} list {city}. These cards are that group."
    if city_n == 0:
        return (
            f"No matching {one} profile lists {city}. "
            f"These cards are the metro Atlanta search ({metro_n} matching profiles)."
        )
    return (
        f"Only {city_n} matching {role} list {city}. "
        f"These cards are the wider metro Atlanta search ({metro_n} matching profiles)."
    )


def _join_counts(pairs, style=0):
    bits = []
    for name, count in pairs:
        if style == 1:
            bits.append(f"{count} profiles say {name}")
        elif style == 2:
            bits.append(f"{name} on {count} profiles")
        elif style == 3:
            bits.append(f"{count} times, {name}")
        elif style == 4:
            bits.append(f"{name} appears {count} times")
        elif style == 5:
            bits.append(f"{count} mentions, the string {name}")
        elif style == 6:
            bits.append(f"{name} shows on {count}")
        elif style == 7:
            bits.append(f"counted {count} under {name}")
        else:
            bits.append(f"{name} ({count})")
    if not bits:
        return ""
    seps = ["; ", ". ", " / ", ", then ", " and also ", " plus ", "; next ", ". Also "]
    sep = seps[style % len(seps)]
    if len(bits) == 1:
        return bits[0]
    return sep.join(bits)


def data_paragraphs(page):
    """Hand-written frames. The frame depends on the city so the sentences differ."""
    if page["kind"] == "index":
        return index_data(page)
    facts = page["facts"]
    stats = facts["stats"]
    role = page["role"]
    style = 0 if page["kind"] == "hub" else {
        "atlanta": 1,
        "alpharetta": 2,
        "marietta": 3,
        "sandy-springs": 4,
        "buckhead": 5,
        "johns-creek": 6,
        "remote": 7,
    }[page["city"]["slug"]]
    place = "metro Atlanta" if page["kind"] == "hub" else page["city"]["name"]
    who = role["plural"]
    lines = []
    metro_n = facts["metro_n"]
    city_n = facts["city_n"]
    query = facts["query"]
    api_total = facts["api_total"]
    lines.append(_count_line(style, who, place, metro_n, city_n, facts["mode"], query, api_total, role["slug"]))
    if stats["titles"]:
        lines.append(_title_line(style, who, stats["titles"]))
    if stats["years_mid"]:
        lines.append(_years_line(style, who, stats["years_n"], stats["years_mid"], stats["matched"]))
    elif stats["years_n"]:
        lines.append(
            f"{stats['years_n']} of the {stats['matched']} {who} list a number of years. "
            "That is too few to treat one number as typical, so none is stated here."
        )
    else:
        lines.append(f"None of these {who} list years on the public profile, so this page does not guess a typical tenure.")
    if stats["skills"]:
        lines.append(_skill_line(style, who, stats["skills"], stats["skill_profiles"], stats["matched"]))
    else:
        lines.append(
            f"Skills on these {who} were too sparse to rank. "
            f"{stats['skill_profiles']} of {stats['matched']} profiles list any skill, and none of those skills appears twice."
        )
    if stats["software"]:
        lines.append(_software_line(style, who, stats["software"], stats["system_profiles"], stats["matched"]))
    else:
        lines.append(
            f"Software is a separate field on the profile. "
            f"{stats['system_profiles']} of these {who} filled it in, and no product was named twice, so this page does not crown one system."
        )
    if stats["certs"]:
        lines.append(_cert_line(style, who, stats["certs"]))
    if stats["areas"]:
        lines.append(_area_line(style, who, stats["areas"], stats["area_count"]))
    lines.append(_mode_line(style, who, facts["remote_n"], stats["temp_n"], metro_n))
    if role["slug"] == "financial-reporting-analyst":
        lines.append(_reporting_gap(style))
    return [line for line in lines if line]


def _count_line(style, who, place, metro_n, city_n, mode, query, api_total, slug):
    extra = ""
    if isinstance(api_total, int) and api_total != metro_n:
        extra = f" The title query returned {api_total} rows before titles that are not this role were set aside."
    if slug == "financial-reporting-analyst" and metro_n == 0:
        return (
            f"The metro Atlanta search for the title {query or 'Financial Reporting Analyst'} returned no profiles "
            "whose title matches a reporting analyst."
            + extra
        )
    if mode == "city":
        options = {
            1: f"In the {place} slice, {city_n} of the {metro_n} matching {who} list that city on the profile.{extra}",
            2: f"{place} is on {city_n} profiles out of {metro_n} matching {who}.{extra}",
            3: f"Count for {place}: {city_n} matching {who}, from a metro pool of {metro_n}.{extra}",
            4: f"Profiles that name {place}: {city_n}. Matching {who} across the metro: {metro_n}.{extra}",
            5: f"{city_n} matching {who} write {place} as their location. The metro pool is {metro_n}.{extra}",
            6: f"Location field equals {place} on {city_n} of {metro_n} matching {who}.{extra}",
        }
        return options.get(style, options[1])
    if mode == "remote":
        return f"{city_n} matching {who} have work mode set to remote. The metro pool is {metro_n}.{extra}"
    if place == "metro Atlanta":
        return f"The metro Atlanta search has {metro_n} matching {who}.{extra}"
    if city_n == 0:
        options = {
            4: f"Zero matching {who} list {place}. Figures below are the metro pool of {metro_n}.{extra}",
            5: f"{place} is not the location on any of the {metro_n} matching {who}. The numbers that follow are that metro pool.{extra}",
            6: f"No location field on these {who} reads {place}. Metro matches: {metro_n}.{extra}",
            7: f"A remote flag is not the same as living in {place}. Metro matches for {who}: {metro_n}.{extra}",
        }
        return options.get(style, f"{place} does not appear on the {metro_n} matching {who}. The figures are that metro pool.{extra}")
    options = {
        2: f"Only {city_n} matching {who} list {place}, so the figures below use the metro pool of {metro_n} instead of that thin slice.{extra}",
        3: f"{place} accounts for {city_n} matching {who}. The rest of the numbers use all {metro_n} metro matches.{extra}",
    }
    return options.get(style, f"{city_n} is too small a set of {who} in {place}. Figures below are the {metro_n} metro matches.{extra}")


def _title_line(style, who, titles):
    shown = _join_counts(titles[:4], style)
    options = {
        0: f"Titles on the matching {who}, with how many profiles use each: {shown}.",
        1: f"The title field on these {who} clusters like this: {shown}.",
        2: f"What the title field actually says, and how often: {shown}.",
        3: f"Counted titles for these {who}: {shown}.",
        4: f"Same search, title strings that repeat: {shown}.",
        5: f"Profile titles worth naming, because they repeat: {shown}.",
        6: f"Repeated titles among these {who} are {shown}.",
        7: f"Work-mode is not a title. The titles that repeat are {shown}.",
    }
    return options[style]


def _years_line(style, who, years_n, mid, matched):
    if mid[1] is None:
        middle = f"the middle listed value is {mid[0]}"
    else:
        middle = f"the middle falls between {mid[0]} and {mid[1]}, both of which appear in the list"
    options = {
        0: f"Years are filled in on {years_n} of {matched} {who}. Of those, {middle}.",
        1: f"{years_n} {who} typed a year count. Among them, {middle}.",
        2: f"A year count is present on {years_n} profiles. For those {who}, {middle}.",
        3: f"Only profiles that list years are in this sentence: {years_n} {who}, and {middle}.",
        4: f"Tenure on the profile is optional. {years_n} {who} used it, and {middle}.",
        5: f"Where years are not blank ({years_n} of these {who}), {middle}.",
        6: f"Listed years, not a guess: {years_n} {who} have a number, and {middle}.",
        7: f"Remote or not, years are still sparse: {years_n} {who} list them, and {middle}.",
    }
    return options[style]


def _skill_line(style, who, skills, skill_profiles, matched):
    shown = _join_counts(skills[:5], style)
    options = {
        0: f"Skills named at least twice, out of {skill_profiles} {who} who list any skill: {shown}.",
        1: f"{skill_profiles} of {matched} {who} list skills. The ones that show up twice or more: {shown}.",
        2: f"Skill field, minimum two profiles: {shown}. That is from {skill_profiles} {who} who filled the field in.",
        3: f"Repeating skills on these {who} ({skill_profiles} profiles had a list): {shown}.",
        4: f"A skill had to appear twice before it is named here. Those skills: {shown}. Lists exist on {skill_profiles} {who}.",
        5: f"From the skill lists ({skill_profiles} {who}): {shown}. One-off skills are left off.",
        6: f"Twice-or-more skills among these {who}: {shown}. {skill_profiles} profiles contributed a list.",
        7: f"Skill lists travel with the person, not with an office. Repeating ones: {shown}. {skill_profiles} {who} had a list.",
    }
    return options[style]


def _software_line(style, who, software, system_profiles, matched):
    shown = _join_counts(software[:5], style)
    options = {
        0: f"The systems field, counted only when a product appears twice: {shown}. {system_profiles} of {matched} {who} filled that field in.",
        1: f"Systems named twice or more: {shown}. The field is blank on the rest. {system_profiles} {who} typed anything.",
        2: f"Products in the systems field with two or more mentions: {shown}. Filled on {system_profiles} {who}.",
        3: f"Software is not inferred from a skill word. From the systems field: {shown}. Entries exist on {system_profiles} {who}.",
        4: f"Systems field repeats: {shown}. {system_profiles} of these {who} used the field.",
        5: f"Where the systems field repeats a product: {shown}. {system_profiles} {who} wrote something there.",
        6: f"Products that clear a count of two in the systems field: {shown}. Field used by {system_profiles} {who}.",
        7: f"Systems listed at least twice, whatever the work mode: {shown}. {system_profiles} {who} completed the field.",
    }
    return options[style]


def _cert_line(style, who, certs):
    shown = _join_counts(certs, style)
    options = {
        0: f"Certification letters that appear at least twice inside the skill or systems text: {shown}. There is no separate certification field.",
        1: f"No certification field exists. Letters found twice in the text that is there: {shown}.",
        2: f"Scanned the skill and systems text for certification letters. Twice or more: {shown}.",
        3: f"Certification count is only what the text repeats. {shown}.",
        4: f"Letters in the free text, minimum two profiles: {shown}.",
        5: f"The profile has no certification box. Repeated letters in skills or systems: {shown}.",
        6: f"Repeated certification letters on these {who}: {shown}.",
        7: f"Certification letters, counted from text, not from a dedicated field: {shown}.",
    }
    return options[style]


def _area_line(style, who, areas, area_count):
    shown = _join_counts(areas, style)
    options = {
        0: f"Locations on the profiles ({area_count} different strings). The frequent ones: {shown}.",
        1: f"{area_count} location strings appear. The ones with more than one profile: shown here if they repeat, otherwise the leaders: {shown}.",
        2: f"Where these {who} say they are: {shown}. Distinct location strings: {area_count}.",
        3: f"Location strings worth listing: {shown}. Distinct values in this set: {area_count}.",
        4: f"The location field is a city string, not a commute calculation. Leaders: {shown}. Distinct strings: {area_count}.",
        5: f"Places written on the profile: {shown}. {area_count} different strings in this set.",
        6: f"Location leaders for these {who}: {shown}. {area_count} distinct strings overall.",
        7: f"Home-area strings, not a map radius: {shown}. Distinct strings: {area_count}.",
    }
    return options[style]


def _mode_line(style, who, remote_n, temp_n, metro_n):
    options = {
        0: f"Work mode is remote on {remote_n} of the {metro_n} metro {who}. A blank work mode is not counted as remote. {temp_n} are marked available for temp work.",
        1: f"Remote is an explicit flag on {remote_n} metro {who}. Blank means unknown, not on-site. Temp availability is checked on {temp_n}.",
        2: f"{remote_n} metro {who} have work mode remote. {temp_n} have the temp flag. Everyone else left those boxes empty or set another value.",
        3: f"Flags, not guesses: remote work mode {remote_n}, temp available {temp_n}, out of {metro_n} metro {who}.",
        4: f"Of {metro_n} metro {who}, {remote_n} flag remote and {temp_n} flag temp. Empty flags stay empty on this page.",
        5: f"Remote flag count is {remote_n}. Temp flag count is {temp_n}. Denominator is {metro_n} metro {who}.",
        6: f"{metro_n} metro {who} are the denominator. Remote flag: {remote_n}. Temp flag: {temp_n}.",
        7: f"The remote page does not invent a national pool. Remote flags in this metro search: {remote_n} of {metro_n} {who}. Temp flags: {temp_n}.",
    }
    return options[style]


def _reporting_gap(style):
    titles = "; ".join(BROADER_REPORTING_TITLES)
    options = {
        0: f"A separate search for Financial Reporting, run the same way, returned 4 profiles. Titles: {titles}. They are not counted as reporting analysts.",
        1: f"Broadening the words to Financial Reporting still returned 4 profiles, titled: {titles}. This page does not relabel them as analysts.",
        2: f"Financial Reporting, not the analyst title, matched 4 profiles: {titles}.",
        3: f"Those 4 Financial Reporting profiles are a different search. Their titles: {titles}.",
        4: f"No analyst title in that broader set of 4. The titles were: {titles}.",
        5: f"The broader Financial Reporting query is 4 people: {titles}. Locations from that call were not kept after a later 502.",
        6: f"Reporting-analyst matches remain zero. The 4 nearby titles from the broader query are: {titles}.",
        7: f"Remote does not create reporting analysts the title search did not have. Broader Financial Reporting titles: {titles}.",
    }
    return options[style]


def index_data(page):
    lines = [
        "Each number is a count of profiles in the metro Atlanta search whose title matched that role. Rows that were a different job were not counted."
    ]
    names = {
        "staff-accountant": "Staff accountants",
        "senior-accountant": "Senior accountants",
        "accounting-manager": "Accounting managers",
        "bookkeeper": "Bookkeepers",
        "payroll": "Payroll profiles",
        "controller": "Controllers",
        "cfo": "CFO and finance-chief profiles",
        "tax-manager": "Tax managers",
        "audit-manager": "Audit managers",
        "financial-reporting-analyst": "Financial reporting analysts",
        "financial-analyst": "Financial analysts",
    }
    for slug, matched, api_total, query in page["facts"].get("index_counts") or []:
        label = names.get(slug, slug)
        if isinstance(api_total, int) and api_total != matched:
            lines.append(
                f"{label}: {matched} matched after the title screen. The query {query} returned {api_total} rows."
            )
        else:
            lines.append(f"{label}: {matched} matched the title query {query}.")
    lines.append(
        "Sandy Springs, Buckhead, and Johns Creek almost never appear as the location string. "
        "People list Atlanta instead. Those city pages say so and show the metro pool."
    )
    lines.append(
        "Education is not on this public payload. Salary came back blank, so no pay figure is stated. "
        "A certification is mentioned only when the letters repeat in the skill or systems text."
    )
    return lines


def paragraphs_html(lines):
    return "\n".join(f"<p>{esc(line)}</p>" for line in lines if line)


def _essay_paragraphs(slug, key):
    path = ROOT / "scripts" / "essays" / f"{slug}.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    block = data.get(key)
    if not isinstance(block, dict):
        return None
    kept = []
    for field in ("duties", "skills", "software", "hiring"):
        for para in block.get(field) or []:
            text = " ".join(str(para).split())
            if not text:
                continue
            if "$" in text or "805" in text or "desired base" in text.lower():
                continue
            if re.search(r"\b(permanent|blind|scout)\b", text, re.I) or "\u2014" in text or "\u2013" in text:
                continue
            kept.append(text)
    return kept or None


def _essay_faqs(slug, key):
    path = ROOT / "scripts" / "essays" / f"{slug}.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    block = data.get(key) or {}
    faqs = []
    for item in block.get("faqs") or []:
        question = " ".join(str(item.get("q") or "").split())
        answer = " ".join(str(item.get("a") or "").split())
        if not question or not answer:
            continue
        blob = question + " " + answer
        if "$" in blob or "805" in blob or "desired base" in blob.lower():
            continue
        if re.search(r"\b(permanent|blind|scout)\b", blob, re.I) or "\u2014" in blob or "\u2013" in blob:
            continue
        faqs.append((question, answer))
    return faqs


def article_parts(page):
    """Return body html (without the FAQ list) and FAQ tuples."""
    import role_city_notes as notes
    import role_city_prose as prose

    if page["kind"] == "index":
        sections = ["<h2>What the metro search counted</h2>", paragraphs_html(index_data(page))]
        sections.append("<h2>How to use these pages</h2>")
        sections.append(paragraphs_html(notes.INDEX_PARAS))
        sections.append("<h2>Role hubs</h2>")
        sections.append(notes.index_links())
        faqs = notes.INDEX_FAQS
        return "\n".join(sections), faqs

    role = page["role"]
    key = "hub" if page["kind"] == "hub" else page["city"]["slug"]
    written = _essay_paragraphs(role["slug"], key) or notes.paragraphs(role["slug"], key)
    sections = ["<h2>The work</h2>", paragraphs_html(written)]
    if page["kind"] == "city":
        sections.append("<h2>The market</h2>")
        sections.append(paragraphs_html(notes.market(role["slug"], key)))
    more = notes.extra(role["slug"], key)
    if more:
        sections.append("<h2>How a search starts</h2>")
        sections.append(paragraphs_html(more))
    if not page.get("live_only"):
        sections.append("<h2>What the public search shows</h2>")
        sections.append(paragraphs_html(data_paragraphs(page)))
    sections.append("<h2>Related pages</h2>")
    # related_html needs the tables from the builder; notes wrapper receives them via page attrs
    sections.append(page.get("_related_html") or "")
    if role["slug"] == "controller" and key == "atlanta":
        faqs = list(prose.CONTROLLER_ATLANTA_FAQS)
    else:
        faqs = _essay_faqs(role["slug"], key) or []
        if len(faqs) < 4:
            faqs = stat_faqs(page)
        faqs = faqs[:6]
    return "\n".join(sections), faqs


def stat_faqs(page):
    facts = page["facts"]
    stats = facts["stats"]
    who = page["role"]["plural"]
    name = page["role"]["name"]
    style = 0 if page["kind"] == "hub" else {
        "atlanta": 1,
        "alpharetta": 2,
        "marietta": 3,
        "sandy-springs": 4,
        "buckhead": 5,
        "johns-creek": 6,
        "remote": 7,
    }[page["city"]["slug"]]
    place = "metro Atlanta" if page["kind"] == "hub" else page["city"]["name"]
    title_bit = _join_counts(stats["titles"][:3], style) or "no repeated title"
    if stats["software"]:
        soft = _join_counts(stats["software"][:3], style)
        soft_a = f"Systems named at least twice: {soft}."
    else:
        soft_a = (
            f"{stats['system_profiles']} of {stats['matched']} profiles used the systems field, "
            "and no product was named twice."
        )
    year_a = (
        f"{stats['years_n']} of {stats['matched']} list years. A middle value is not stated when fewer than 8 do."
        if not stats["years_mid"]
        else _years_line(style, who, stats["years_n"], stats["years_mid"], stats["matched"])
    )
    count_a = _count_line(
        style, who, place, facts["metro_n"], facts["city_n"], facts["mode"],
        facts["query"], facts["api_total"], page["role"]["slug"],
    )
    bank = {
        0: [
            (f"How many {who} matched?", count_a),
            (f"Which {name} titles repeat?", f"Repeated titles: {title_bit}."),
            (f"What about years for {who}?", year_a),
            (f"Which systems show up for {who}?", soft_a),
            (f"How many {who} flag remote?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        1: [
            (f"What did the Atlanta search return for {who}?", count_a),
            (f"Which titles are on those {who}?", f"The repeating titles are {title_bit}."),
            (f"Did enough {who} list years?", year_a),
            (f"What is in the systems field for {who}?", soft_a),
            (f"Are these {who} marked remote or temp?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        2: [
            (f"How thin is the Alpharetta slice of {who}?", count_a),
            (f"What title strings repeat for {who}?", f"Title counts: {title_bit}."),
            (f"Can you quote years for {who}?", year_a),
            (f"Any system named twice among {who}?", soft_a),
            (f"What do the remote and temp flags say for {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        3: [
            (f"How many {who} list Marietta?", count_a),
            (f"What do those {who} call themselves?", f"Repeating title strings: {title_bit}."),
            (f"Is there a years figure for {who}?", year_a),
            (f"Which products are in the systems field for {who}?", soft_a),
            (f"How often is remote or temp flagged for {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        4: [
            (f"Do any {who} list Sandy Springs?", count_a),
            (f"So which titles are you counting for {who}?", f"Counted titles: {title_bit}."),
            (f"Why might years be missing for {who}?", year_a),
            (f"Did {who} name a system more than once?", soft_a),
            (f"What should I not infer about remote {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        5: [
            (f"Is Buckhead on the {who} profiles?", count_a),
            (f"Which {name} titles made the count?", f"Titles in the count: {title_bit}."),
            (f"How many {who} typed years?", year_a),
            (f"What systems, if any, repeat for {who}?", soft_a),
            (f"How are remote and temp marked for {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        6: [
            (f"Do {who} list Johns Creek?", count_a),
            (f"What titles passed the screen for {who}?", f"Passing titles that repeat: {title_bit}."),
            (f"Are years filled in for {who}?", year_a),
            (f"Is there a systems pattern for {who}?", soft_a),
            (f"What do blank remote flags mean for {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
        7: [
            (f"How many {who} are flagged remote?", count_a),
            (f"Which titles are in the {name} count?", f"Repeating titles in the count: {title_bit}."),
            (f"Do remote-flagged {who} list years?", year_a),
            (f"What systems are on the {who} profiles?", soft_a),
            (f"Is a blank work mode treated as remote for {who}?", _mode_line(style, who, facts["remote_n"], stats["temp_n"], facts["metro_n"])),
        ],
    }
    return bank[style]


def hero_lead(page):
    import role_city_prose as prose

    proof = prose.PROOF
    if page["kind"] == "index":
        return "Counts on this directory come from the public metro Atlanta candidate search. " + proof
    if page["kind"] == "hub" and page["role"].get("hub_only"):
        # POSITIONS_WE_PLACE_v1: position hubs have no city pages and no counts.
        return page["role"]["lead"] + " " + proof
    if page["kind"] == "hub":
        return (
            f"This hub is the metro Atlanta search for {page['role']['plural']}. "
            "City pages say when a city name is missing from the profiles. " + proof
        )
    if page["role"]["slug"] == "controller" and page["city"]["slug"] == "atlanta":
        return (
            "Staff Financial Group recruits controllers in Atlanta for Direct Hire, contract, and interim roles. "
            "The figures under the search are counts from the public metro candidate list. " + proof
        )
    place = "remote roles" if page["city"]["slug"] == "remote" else page["city"]["name"]
    if page.get("live_only"):
        return (
            f"Staff Financial Group recruits {page['role']['plural']} for {place}. "
            "The search below shows live candidate previews, and names stay off the page. " + proof
        )
    return (
        f"Staff Financial Group recruits {page['role']['plural']} for {place}. "
        "Profile counts below are from the public search, and names stay off the page. " + proof
    )
