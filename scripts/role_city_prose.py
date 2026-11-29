"""Real role and city copy for the Staff Financial recruiter pages.

Pay figures are the median desired base from the public salary guide table:
805 candidate questionnaires, January through October 2026. No ranges are invented.
"""

from __future__ import annotations

import html
import re

PROOF = (
    "Led by a Big 4 CPA who has been placing accounting and finance talent since 1998."
)

# Exact questions and answers from the live Atlanta controller page.
CONTROLLER_ATLANTA_FAQS = [
    (
        "How fast can I see controller candidates?",
        "Enter a title and ZIP above to preview candidates right away. Request a résumé and a recruiter follows up.",
    ),
    (
        "Can I get an interim controller while I search?",
        "Yes. We place Contract and Temp accounting help so close and payroll keep running while the Direct Hire search runs.",
    ),
    (
        "Do you only place CPAs?",
        "No. We place controllers with and without a CPA, based on what your job needs.",
    ),
    (
        "Which areas do you cover?",
        "Metro Atlanta, including Alpharetta, Buckhead, Midtown, Marietta, Duluth, and Peachtree Corners, plus remote controllers.",
    ),
    (
        "What does it cost?",
        "Tell us about the job and we'll send a free quote.",
    ),
]


def _p(*paragraphs):
    return "\n\n".join(paragraphs)


CITY = {
    "atlanta": _p(
        "Atlanta hiring for finance people is a city search, not a suburb search with the city name pasted on. Offices cluster downtown along the connector, in Midtown towers, and in a scatter of close-in buildings where a regional staff still closes the books for a plant or a sales region that sits somewhere else. The first practical question is how the person gets there. MARTA reaches some downtown and Midtown desks. It does not reach a lot of the industrial pockets inside I-285. A paid parking deck is part of the offer. If the seat is five days on site, say so before anyone drives in for a meeting.",
        "The work itself is mixed, which is why one generic accountant description fails here. A professional-services firm needs time and billing and a work-in-process schedule that a partner will actually read. A distributor lives on inventory, freight, and rebate reconciliations. A healthcare operator cares about department results, payer cash, and grant rules. A private company getting ready for a sale wants someone who has sat through a quality-of-earnings review. Public-company reporting shows up, but plenty of Atlanta searches are private. Do not assume a 10-K.",
        "Close week is still mostly in the building. Staff and analysts often keep two or three days at home. The person who signs the payroll file, owns the close calendar, or sits with the auditors is expected on site when the numbers lock. Hybrid offers fall apart when that rule was never said out loud. We ask on the first call. We also ask which system the team really runs. ERP experience is not the name of a ledger.",
        "Candidates who will take an intown desk usually live in Decatur, Brookhaven, Smyrna, or another close-in neighborhood. People in Cobb or North Fulton will do it for a senior seat when the week is not five full days on the connector. If the hiring manager will not flex, we say that early. Losing a finalist to a 90-minute drive is a planning miss.",
        "We do not name client companies, and we do not publish a fee. A search starts when you send the role, the system, the on-site days, and whether you need Direct Hire, contract, or interim coverage. The form on this page is that note.",
    ),
    "alpharetta": _p(
        "Alpharetta finance hiring sits on the GA-400 corridor, not inside the connector. Windward Parkway and North Point Parkway hold software, payments, and data companies whose books include subscription revenue, deferred revenue, and more than one entity. Downtown Alpharetta and Avalon add a different seat: a smaller headquarters or a professional firm that wants one strong generalist. Both are real. They are not the same search.",
        "People who take these jobs usually live in Roswell, Johns Creek, Milton, or Cumming. They chose North Fulton so they would not cross I-285 every morning. A role that demands five days in a Perimeter tower will lose them. A role in Windward with close week on site is a normal ask. Analyst work is often hybrid. The person who owns the close is usually in the office when the numbers lock and the auditors or the investors ask questions.",
        "The systems follow the company, not the zip code. Smaller firms live in QuickBooks. Growing software companies move to NetSuite or Sage Intacct and then discover the first implementation was thin. Payments companies care about settlement reconciliations and fee expense, not only a generic bank rec. If the job is a first outside audit, say that. Plenty of Alpharetta companies are past startup and not yet a public filer.",
        "Traffic on 400 is the commute story. A candidate in East Cobb can reach Windward, but they will tell you if the role is really a Perimeter job in disguise. We screen that before you spend a Friday on interviews. We also screen whether the person has worked in a venture-backed shop or only in a mature regional office. Those are different closes.",
        "Direct Hire is the path when the seat should stay. Contract and interim cover a system change, a quarter-end crunch, or the months while a Direct Hire search runs. No fee is printed on this page. Tell us the role through the form and we will send a quote.",
    ),
    "marietta": _p(
        "Marietta and East Cobb hiring is Cobb County work. The Square, Barrett Parkway, and the I-75 corridor hold manufacturing, construction, distribution, and regional offices that support a plant or a fleet. This is not the Windward software search, and it is not a Midtown headquarters search. The books often include job cost, inventory, and a payroll that is more than salaried staff.",
        "Candidates come from Kennesaw, Smyrna, Acworth, and East Cobb. They will drive I-75. They are less interested in a daily trip through the connector to an intown tower. On-site work is more common here than in north Fulton analyst shops. Controllers and managers are usually in the building for close. A hybrid staff role can work if the warehouse or the plant still sees the person during the week.",
        "Systems tilt practical. QuickBooks and mid-market ledgers are common. So are older manufacturing systems tied to inventory and purchasing. A candidate who has only closed a software subscription book may not be the one who can explain a job-cost variance to an owner. We ask about that before we introduce anyone.",
        "Family-owned companies and supplier businesses show up often. The finance hire may report to an owner, not to a board committee. Lender reporting still matters when there is a line of credit or equipment debt. Audit readiness matters when a customer or a buyer asks for reviewed numbers. Say which of those is real for this seat.",
        "Direct Hire fits a seat you want to keep. Contract coverage fits a system change, a physical inventory, or the gap while you hire. We do not publish a rate. Use the form and we will quote the search.",
    ),
    "sandy-springs": _p(
        "Sandy Springs finance seats cluster at Perimeter Center, where GA-400 meets I-285, and along the hospital row people call Pill Hill. Regional headquarters, insurers, and medical groups sit next to professional firms. The search is not a Windward product-company search, and it is not a Marietta plant search. It is a Perimeter headquarters search with a medical neighbor.",
        "People drive from Dunwoody, Roswell, and Buckhead, or they ride the MARTA red line to a Perimeter station and still need a last mile. The interchange is the daily tax. A role that says hybrid but means four days in the tower will lose candidates who counted on two. Close week in the office is a fair rule. Pretending every week is close week is not.",
        "The work is headquarters work. Consolidations, department reporting, payer or premium cash, and audit schedules show up more than job-cost ledgers. Hospitals and physician groups need people who can live with cost centers and a calendar set by operations, not by a product release. Corporate groups need people who can explain the same numbers to a regional president and to a home office.",
        "Systems are whatever the parent company standardized. That might be SAP, Oracle, Workday, NetSuite, or a ledger the local team hates and still has to close. We ask for the real name. We also ask whether the Sandy Springs desk owns the close or only feeds a consolidating team somewhere else. Those are different jobs.",
        "Direct Hire is for a seat that should remain. Contract and interim help when a system changes, an audit peaks, or a leader is out. No fee is listed here. The form is how you get a quote.",
    ),
    "buckhead": _p(
        "Buckhead finance hiring sits on Peachtree Road, around Lenox, and in the village offices, not on a plant floor and not in a Windward park. Investment firms, real estate groups, professional practices, and family companies hire here. The person across the table is often an owner, a partner, or a small investment team. Board packs and lender calls are normal. A giant shared-service close is less common.",
        "The drive from Midtown is short and the parking is not. Candidates who live in town will take Buckhead. Candidates in Cobb or Gwinnett will ask how many days are real. In-office expectations run higher here than in analyst shops farther north. If the partner wants four days on Peachtree, say that. A surprise badge on day three ends searches.",
        "The books follow the asset. Real estate means property-level statements, debt, and cam or rent rolls. Investment firms mean capital accounts, management fees, and reporting to partners who read every line. Professional firms mean partner compensation and a work-in-process number that cannot be a guess. Family companies mean a controller who can talk to the owner without a slide deck.",
        "Systems range from QuickBooks in a family office to a real estate or fund package the last hire chose. We do not pretend they are all NetSuite. We ask. We also ask whether the hire will manage people or be the only finance person. Both exist on this stretch of Peachtree.",
        "Direct Hire is the usual path for a partner-level need. Interim and contract cover a transaction, a refinance, or the months a Direct Hire search needs. We do not print a fee. Send the role in the form.",
    ),
    "johns-creek": _p(
        "Johns Creek hiring is smaller-campus work along Medlock Bridge and State Bridge, north of the worst of I-285. Technology, healthcare, and private companies sit in low offices, not in Perimeter towers and not in a Marietta plant. Teams are often thin. One finance person may touch the close, a payroll review, and the board package in the same month.",
        "Candidates drive from Alpharetta, Cumming, and Suwanee. They picked this side of north Fulton to keep the commute short. A job that is secretly a daily Perimeter commute will not stick. Hybrid analyst work is common. The person who owns the books is still in the office for close and for any lender or investor meeting.",
        "Because the teams are small, the seat is rarely a narrow specialist. A staff accountant may be the only one posting entries. An accounting manager may also watch cash. A controller may be the whole department. We ask how many people are in finance today, not how many the org chart hopes for next year.",
        "Systems are often QuickBooks or a mid-market ledger that grew up with the company. Healthcare offices add billing and payer cash. Technology offices add deferred revenue even when the company is not a big software name. We screen for the actual file, not for a logo on a resume.",
        "Direct Hire fits when you need the person to stay. Contract fits a system cleanup or a short spike. Interim fits the months you need a leader while a Direct Hire search runs. The quote comes from the form. We do not publish a rate.",
    ),
    "remote": _p(
        "Remote finance hiring for this firm still starts from the same talent network that serves metro Atlanta. The cards on this page are metro candidates we can talk to about remote work. Their home city is shown so you can see the time zone and the commute they already accepted. The label means they are open to a remote seat. It does not mean we invented a national roster.",
        "The job itself has no drive. It has overlap. Most of these searches want someone who can sit in Eastern time for close calls and can cover Central time when a plant or a customer is there. A team that needs a live person at 7 a.m. Pacific should say that. We will not pretend every remote candidate will do it.",
        "Tools matter more than the office. The ledger, the payroll system, the close checklist, and the file share have to work from a house. Close week may be a string of video calls instead of a conference room. The person still has to hit the same deadlines. Home office is not a lighter close.",
        "Pay state is a real question and it is not answered on this page. Where the company can employ someone, and whether a contractor must sit on our payroll, gets settled in the search. We do not publish a list of states. Tell us the state you can hire in when you send the form.",
        "Direct Hire, contract, and interim all work remotely when the work can be done on a screen. Contract can be employer-of-record payroll. Direct Hire is your employee. Neither path has a printed fee here. The form is the start.",
    ),
}


def _esc_paragraphs(text):
    return "".join(f"<p>{html.escape(p.strip())}</p>" for p in text.split("\n\n") if p.strip())


def hero(kind, role, city):
    if kind == "index":
        return (
            "These pages are the role and city searches we run for accounting and finance seats. "
            "Open a role, then a city, and you will see live preview cards from the talent network. "
            + PROOF
        )
    if kind == "hub":
        return (
            f"This hub is the metro Atlanta and remote map for {role['plural']}. "
            f"Each city page has its own market notes and its own preview. {PROOF}"
        )
    if role["slug"] == "controller" and city["slug"] == "atlanta":
        return (
            "Staff Financial Group recruits controllers in Atlanta for Direct Hire, contract, and interim roles. "
            "Preview screened candidates from our live talent network, then use the Get Started form to start a search. "
            + PROOF
        )
    place = "remote roles" if city["slug"] == "remote" else city["name"]
    return (
        f"Staff Financial Group recruits {role['plural']} for {place}. "
        "The preview cards are real people from the live talent network. "
        "Names, employers, and schools stay off the card. "
        + PROOF
    )


def related_html(page, city_by, role_by, nearby, loc_page):
    kind = page["kind"]
    if kind == "index":
        items = []
        # filled by body from ROLES; keep a simple hub list here via page if present
        return ""
    role = page["role"]
    items = []
    if kind == "hub":
        for city in city_by.values():
            label = f"{role['name']} recruiters in {city['name']}"
            if city["slug"] == "remote":
                label = f"{role['name']} recruiters for remote roles"
            items.append(f'<li><a href="/{role["slug"]}-recruiters-{city["slug"]}">{html.escape(label)}</a></li>')
        return '<ul class="role-links">' + "".join(items) + "</ul>"
    city = page["city"]
    for slug in nearby[city["slug"]]:
        other = city_by[slug]
        if slug == "remote":
            label = f"{role['name']} recruiters for remote roles"
        else:
            label = f"{role['name']} recruiters in {other['name']}"
        items.append(f'<li><a href="/{role["slug"]}-recruiters-{slug}">{html.escape(label)}</a></li>')
    for slug in role["related"]:
        other = role_by[slug]
        if city["slug"] == "remote":
            label = f"{other['name']} recruiters for remote roles"
        else:
            label = f"{other['name']} recruiters in {city['name']}"
        items.append(f'<li><a href="/{slug}-recruiters-{city["slug"]}">{html.escape(label)}</a></li>')
    loc = loc_page[city["slug"]]
    items.append(f'<li><a href="{html.escape(loc)}">Accounting recruiters in this market</a></li>')
    items.append('<li><a href="/salary-guide-2027">2027 Salary Guide</a></li>')
    items.append(f'<li><a href="/{role["slug"]}-recruiters">{html.escape(role["name"])} recruiters hub</a></li>')
    return '<ul class="role-links">' + "".join(items) + "</ul>"
