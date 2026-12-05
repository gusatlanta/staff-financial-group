"""State rules for a finance hire, one list per national city page (HIRING_RULES_v1, 2026-11-30).

build_national_cities.py renders each list as a "Hiring Finance Staff in <state>" panel under the
page's "Rules That Shape a Finance Hire" paragraph. MedPoint and LawStaff added the same kind of
panel to their U.S. metro pages on 11-30. These lines cover what that paragraph leaves out:
pay history bans, credit check limits (finance staff are often credit checked) and how CPA
licensing and mobility work in the state, plus the pay posting rule in different words.

Keep each line general and accurate; the page labels the panel general information, not legal
advice. Plain text only: no "&", no em or en dashes. Word each page's lines on their own, even
where two pages share a state, so the pages do not repeat each other.
"""

NOTE = (
    "General information, not legal advice. These rules change and some depend on company size, "
    "so confirm the current version with your employment counsel before you post a job or make an offer."
)

RULES = {
    "new-york-ny": [
        "Employers with four or more employees must post a good-faith pay range for jobs done at least partly in New York State, and New York City has its own posting rule on top of that.",
        "State and city law both bar asking candidates what they earn now or earned before, or using that number to set an offer.",
        "New York City limits credit checks in hiring, with exceptions such as some roles with authority over large funds or financial agreements.",
        "The New York State Education Department licenses CPAs, and the state lets CPAs in good standing elsewhere practice here under its practice privilege. A controller or analyst in industry does not legally need the license; attest work and the CPA title do.",
    ],
    "los-angeles-ca": [
        "With 15 or more employees, a California employer must put the pay scale in each job posting and give it to an applicant who asks.",
        "California Labor Code section 432.3 bars questions about an applicant's past pay and the use of pay history to set an offer.",
        "Section 1024.5 of the Labor Code allows credit reports only for certain jobs, such as managers, named signers on company bank accounts and people with access to large amounts of cash.",
        "The California Board of Accountancy licenses CPAs. Out-of-state CPAs can practice under the state's practice privilege, and only attest work or using the title calls for the license.",
    ],
    "san-francisco-ca": [
        "Bay Area postings need a pay scale once the employer has 15 or more employees, and any applicant can ask for the scale of the job they applied for.",
        "California employers of any size are barred from asking what a candidate earned before, though the candidate may volunteer it.",
        "Employment credit checks in California are limited to listed exceptions, which include managerial jobs and positions that can sign on or move money from company accounts.",
        "CPA licensing runs through the California Board of Accountancy. A CPA licensed in another state can generally work here under practice privilege, and finance roles outside public accounting rarely require the license by law.",
    ],
    "chicago-il": [
        "Once an Illinois employer reaches 15 employees, each job posting has to state the pay scale for the role and give a general description of its benefits.",
        "Under the Illinois Equal Pay Act, neither the candidate nor a former employer may be asked about wage or salary history.",
        "The Employee Credit Privacy Act allows a credit check only when good credit is a bona fide requirement of the job, such as some roles with access to cash, assets or confidential financial data.",
        "Illinois CPA licenses come from the Department of Financial and Professional Regulation, and CPAs licensed in substantially equivalent states can practice here. Industry finance roles do not legally require the license.",
    ],
    "dallas-tx": [
        "Neither a posted pay range nor a ban on pay history questions is required of private employers in Texas, so both are choices you make for your search.",
        "A Texas non-compete holds up in court when its time limit, geography and scope are reasonable, so we ask finance candidates what they signed at their last job.",
        "Credit and background checks follow the federal Fair Credit Reporting Act: written consent first, and notice before you turn down a candidate because of the report.",
        "The Texas State Board of Public Accountancy licenses CPAs, and CPAs from other states can usually practice here under its mobility rules. A license is a legal requirement only for attest work and the CPA title.",
    ],
    "houston-tx": [
        "Texas law neither forces a pay range into a posting nor stops an employer from asking about current pay, though many energy candidates expect a range up front.",
        "A reasonable non-compete is enforceable in Texas, which matters when you recruit from a competitor in the same basin or sector.",
        "Federal Fair Credit Reporting Act steps apply to any background or credit report: get written permission first and give notice before acting on what it shows.",
        "CPAs in Texas are licensed by the Texas State Board of Public Accountancy. Out-of-state licensees can generally practice through mobility, and an industry controller or analyst does not need the license by law.",
    ],
    "austin-tx": [
        "Private employers in Texas may ask about pay history and are not required to post a range, but candidates relocating from California or Colorado are used to both.",
        "Texas will hold a candidate to a reasonable non-compete, so the agreement they signed at their current company comes up in our first call, not after the offer.",
        "Background and credit checks run under the federal Fair Credit Reporting Act, which calls for the candidate's written consent and a notice before an adverse decision.",
        "Austin startups often ask for a CPA. The license comes from the Texas State Board of Public Accountancy, CPAs from other states can usually practice under mobility, and only attest work requires it by law.",
    ],
    "miami-fl": [
        "Florida has no pay range posting law and no statewide ban on asking about pay history.",
        "A 2025 Florida law made non-competes easier to enforce against higher earners, so we ask finance leaders about any agreement they signed before an offer.",
        "No Florida statute limits employment credit checks; the federal Fair Credit Reporting Act sets the consent and notice steps.",
        "The Florida Board of Accountancy licenses CPAs, and CPAs licensed in other states can generally practice in Florida without a new license. Industry roles need the license only when you make it a requirement.",
    ],
    "boston-ma": [
        "Once a company has 25 or more employees in Massachusetts, its postings must carry a pay range, and it must give the range to an applicant or employee who asks about the job.",
        "Asking a candidate about salary history has been barred in Massachusetts since 2018.",
        "Most non-competes signed in Massachusetts since 2018 cannot last more than 12 months, and they never bind hourly, non-exempt staff.",
        "The Massachusetts Board of Public Accountancy licenses CPAs, and out-of-state CPAs can practice here under mobility. A license matters by law for attest work and the CPA title, not for a controller seat in industry.",
    ],
    "washington-dc": [
        "Every District employer must include the lowest and highest pay in a job posting and tell candidates about health benefits before the first interview.",
        "District law bars asking about a candidate's wage history.",
        "The District's Fair Credit in Employment law bars most employers from using credit information in hiring, with narrow exceptions, such as a check that another law requires.",
        "CPA licenses in the District are issued by the DC Board of Accountancy, and a CPA licensed in a state can usually practice here under mobility. Government contractor finance roles may also need a security clearance, which we confirm early.",
    ],
    "seattle-wa": [
        "In Washington, a company employing 15 or more people has to show a wage scale or salary range in each posting, along with a general description of benefits and other compensation.",
        "A Washington employer cannot seek a candidate's pay history, whether from the candidate or from a former employer.",
        "Washington allows a credit check in hiring only when it is substantially job related and the reason is given in writing.",
        "The Washington State Board of Accountancy licenses CPAs, and CPAs in good standing in another state can generally practice here under mobility. Industry finance roles need the license only for the title or attest work.",
    ],
    "denver-co": [
        "Every Colorado posting has to show the pay range and describe the benefits in general terms, and the rule covers remote jobs that could be done from Colorado.",
        "Colorado bars asking about pay history and bars using it to set pay.",
        "The state's Employment Opportunity Act limits credit checks to jobs where credit is substantially related to the work, such as some finance and management roles.",
        "The Colorado State Board of Accountancy licenses CPAs. Colorado lets CPAs licensed elsewhere practice under mobility, and the license is required by law only for attest work and the title.",
    ],
    "charlotte-nc": [
        "Private employers in North Carolina may ask about pay history, and no state law makes them post a pay range.",
        "North Carolina enforces non-competes that are in writing, signed, supported by consideration and reasonable in time and territory.",
        "North Carolina sets no limit of its own on credit checks in hiring, so federal Fair Credit Reporting Act consent and notice rules are what apply.",
        "The North Carolina State Board of CPA Examiners licenses CPAs, and CPAs from substantially equivalent states can practice here. Bank and fintech roles in Charlotte often list the CPA as preferred rather than required.",
    ],
    "nashville-tn": [
        "Tennessee has no law requiring pay ranges in postings and no ban on asking private-sector candidates about pay history.",
        "Tennessee courts enforce reasonable non-competes, so we ask healthcare finance candidates what their current employer had them sign.",
        "For credit and background reports, the federal Fair Credit Reporting Act governs, and Tennessee adds no separate limit for private employers.",
        "Tennessee CPAs hold licenses from the Tennessee State Board of Accountancy, and an out-of-state CPA can generally practice in Tennessee through mobility. Industry roles do not require the license by law.",
    ],
    "phoenix-az": [
        "Arizona leaves pay ranges out of its posting rules and does not bar questions about a candidate's pay history.",
        "Arizona courts enforce non-competes they find reasonable, so we ask candidates about any agreement they signed before an offer.",
        "Federal Fair Credit Reporting Act rules govern credit and background checks: written consent before the check, notice before an adverse decision.",
        "Arizona CPAs are licensed by the Arizona State Board of Accountancy; a licensee from another state can usually practice in Arizona under mobility. Only attest work and the CPA title need the license by law.",
    ],
}
