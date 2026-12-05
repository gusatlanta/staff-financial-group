"""Sentences that described copied metro cards, rewritten for live-search pages (FINISH_HELD_ROLE_PAGES_v1).

Applied to the notes and essays sources once, and by finish_held_role_pages.py to the
pages it ships. Old text on the left, new text on the right.
"""

REWRITES = {
    "This page says how many profiles set it and uses the metro pool when that number is too small.":
        "Few profiles set it, so ask about remote work on the first call.",
    "This page reports that count and uses the metro pool when the flag is too rare to stand alone.":
        "Ask each candidate about remote work rather than relying on the flag.",
    "If this page is showing the metro pool, that is because the flag was too thin, and the note should still say you will accept someone who lives in the metro and works from a house.":
        "Your job note should still say you will accept someone who lives in the metro and works from a house.",
    "The talent is the same metro pool, people who have told us they will take a remote chair.":
        "The talent is our metro Atlanta network, including people who have told us they will take a remote chair.",
    "If the public location line never says Johns Creek, the page shows the metro pool and explains why.":
        "Few profiles list Johns Creek itself, so the search below looks within driving distance of it.",
    "The city slice in the public data is thin, so the preview is the metro pool and the page says so.":
        "Few profiles list Marietta itself, so the search below looks within driving distance of it.",
    "If the page is using the metro pool, it is because too few profiles set the flag.":
        "Too few profiles set the flag to rely on it.",
    "Do not treat the rest of the metro pool as remote just because the page says remote.":
        "Do not treat the rest of the metro network as remote just because the page says remote.",
    "The page counts it and uses the metro pool when the flag is too thin to describe a bench.":
        "Too few profiles set it to describe a bench.",
    "This page reports it and falls back to the metro pool when the flag is too thin.":
        "Ask about remote work on the first call rather than relying on the flag.",
}
