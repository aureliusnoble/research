"""
Heuristic four-tier classifier for history modules.

Tiers:
  tier1 = Region/domain   (Britain & Ireland, Continental Europe, Americas, Africa,
                           Asia, Middle East & North Africa, Global & Transnational,
                           Methodology & Theory, Multi-region)
  tier2 = Sub-region OR Period
  tier3 = Thematic lens   (Political & Diplomatic, Economic & Social,
                           Cultural & Intellectual, Religious, Military & War,
                           Imperial & Colonial, Gender & Sexuality, Race & Ethnicity,
                           Science Technology & Medicine, Environmental,
                           Legal & Constitutional, Urban, Migration, Methodology,
                           Public History & Heritage)
  tier4 = Granular topic  (the module title itself, normalised)

The classifier is keyword-based; it will mis-classify some edge cases but works
well on tens of thousands of titles in aggregate. Edit the keyword tables to
tune.
"""
from __future__ import annotations
import re

# ---------------------------------------------------------------------------
# Region detection
# ---------------------------------------------------------------------------

REGION_PATTERNS = [
    ("Britain & Ireland", [
        r"\bbritain\b", r"\benglish?\b", r"\bengland\b", r"\bscotland\b",
        r"\bscottish\b", r"\bwales\b", r"\bwelsh\b", r"\birish?\b",
        r"\bireland\b", r"\bbritish\b", r"\bulster\b", r"\bunion(?:ist)?\b",
        r"\btudor", r"\bstuart", r"\bvictorian\b", r"\bedwardian\b",
        r"\bjacobean\b", r"\bgeorgian\b", r"\bnorman", r"\banglo[- ]saxon",
        r"\bplantagenet", r"\bhanoverian\b", r"\bwhig\b", r"\btory\b",
        r"\bglorious revolution\b", r"\bcivil wars?\b.*\benglish",
        r"\bblitz\b", r"\bparliament\b.*\b(uk|english|british)",
    ]),
    ("Continental Europe", [
        r"\beurope", r"\bfranc[eo]\b", r"\bfrench\b", r"\bgerman", r"\bprussia",
        r"\baustria", r"\bhabsburg", r"\bholy roman empire\b", r"\bital(?:y|ian)\b",
        r"\bspanish?\b", r"\bspain\b", r"\bportug", r"\bdutch\b", r"\bnetherlands\b",
        r"\bbelgi", r"\bswiss\b", r"\bswitzerland\b", r"\bscandinav", r"\bnordic\b",
        r"\bnorw", r"\bsweden\b", r"\bswedish\b", r"\bdenmark\b", r"\bdanish\b",
        r"\bfinland\b", r"\bfinnish\b", r"\bicelandic\b", r"\bpoland\b", r"\bpolish\b",
        r"\bczech", r"\bslovak", r"\bhungar", r"\bromania", r"\bbulgaria",
        r"\byugoslav", r"\bbalkan", r"\bgreek", r"\bgreece\b", r"\bbyzantium\b",
        r"\bbyzantine", r"\botto?man", r"\brussia", r"\bsoviet", r"\bussr\b",
        r"\bukraine", r"\bukrainian\b", r"\bbelarus", r"\bbaltic",
        r"\bnapole", r"\bbismarck", r"\bvers ailles", r"\breformation\b",
        r"\brenaissance\b", r"\bcarolingian\b", r"\bmerovingian\b",
        r"\benlightenment\b", r"\bvichy\b", r"\bnazi", r"\bthird reich\b",
        r"\bweimar\b", r"\bfascis", r"\bholoc", r"\bshoah\b",
    ]),
    ("Americas", [
        r"\bunited states\b", r"\bamerican?\b", r"\bus history\b", r"\busa\b",
        r"\bcolonial america\b", r"\bcivil war\b.*\bamerican", r"\bjim crow\b",
        r"\bcanad", r"\bmexic", r"\bbrazil", r"\bargentin", r"\bchile",
        r"\bperu", r"\bcuba", r"\bvenezuela", r"\bcolombia", r"\bcaribbean\b",
        r"\bhaiti", r"\bjamaic", r"\blatin america", r"\bandes\b",
        r"\bnew world\b", r"\bconquistador", r"\baztec", r"\binca", r"\bmaya\b",
        r"\bwest indies\b", r"\bnorth america", r"\bsouth america",
    ]),
    ("Africa", [
        r"\bafrica", r"\bsub[- ]saharan\b", r"\begypt", r"\bnubia",
        r"\bethiopia", r"\bsouth africa", r"\bapartheid\b", r"\bnigeria",
        r"\bkenya", r"\bzimbabwe", r"\brhodesia\b", r"\btanzania",
        r"\buganda", r"\bghana", r"\bcongo\b", r"\bsenegal", r"\bmali\b",
        r"\bsahara", r"\bswahili\b", r"\bzulu\b", r"\byoruba\b", r"\bigbo\b",
        r"\bmaghreb\b", r"\bsudan", r"\bsomalia",
    ]),
    ("Middle East & North Africa", [
        r"\bmiddle east", r"\barab", r"\bislamic\b", r"\bislam\b", r"\bmuslim",
        r"\biran", r"\bpersia", r"\biraq", r"\bsyria", r"\bturkey\b",
        r"\bturkish\b", r"\botto?man\b", r"\blevant\b", r"\bpalestin",
        r"\bisrael", r"\bzionis", r"\blebanon", r"\bjordan",
        r"\bsaudi\b", r"\byemen", r"\bgulf states\b", r"\bcaliph", r"\bsuf",
        r"\bquran\b", r"\bbedou", r"\bnorth africa\b",
    ]),
    ("Asia", [
        r"\bchina\b", r"\bchinese\b", r"\bjapan", r"\bkorea", r"\bvietnam",
        r"\bcambodia", r"\bthai", r"\blaos", r"\bphilippin", r"\bindonesia",
        r"\bmalays", r"\bsingap", r"\bburma", r"\bmyanmar", r"\bindia",
        r"\bindian\b", r"\bpakistan", r"\bbangladesh", r"\bsri lanka",
        r"\bnepal", r"\bafghan", r"\btibet", r"\bmongol", r"\bsiber",
        r"\beast asia", r"\bsouth asia", r"\bsoutheast asia\b",
        r"\bcentral asia\b", r"\bsilk road\b", r"\bming\b", r"\bqing\b",
        r"\bhan dyn", r"\btang dyn", r"\bsong dyn", r"\bedo\b",
        r"\bmeiji\b", r"\btokugawa\b", r"\bsamurai\b", r"\braj\b", r"\bmughal",
        r"\bbuddh", r"\bhindu", r"\bsikh\b", r"\bjain",
    ]),
    ("Global & Transnational", [
        r"\bglobal\b", r"\btransnational\b", r"\bworld history\b",
        r"\binternational\b", r"\bcold war\b", r"\bworld war\b", r"\bww[12]\b",
        r"\bfirst world war\b", r"\bsecond world war\b", r"\bgreat war\b",
        r"\bglobalisation\b", r"\bglobalization\b", r"\bdiaspora\b",
        r"\boceanic\b", r"\batlantic world\b", r"\bpacific world\b",
        r"\bindian ocean\b", r"\bmediterran",
    ]),
    ("Methodology & Theory", [
        r"\bhistoriograph", r"\bphilosophy of history\b", r"\bhistorical method",
        r"\bdisciplines? of history\b", r"\bapproaches to history\b",
        r"\bsources?\b.*\bhistory\b", r"\btheory and method", r"\bdigital history\b",
        r"\bpublic history\b", r"\bheritage\b", r"\bmemory studies\b",
        r"\bhistory and theory\b", r"\barchives?\b", r"\bdissertation\b",
        r"\bresearch methods?\b",
    ]),
]

REGION_FALLBACK = "Multi-region"


def detect_region(text: str) -> str:
    for region, pats in REGION_PATTERNS:
        for p in pats:
            if re.search(p, text):
                return region
    return REGION_FALLBACK


# ---------------------------------------------------------------------------
# Period detection (used for tier2 when region is not Methodology)
# ---------------------------------------------------------------------------

PERIOD_PATTERNS = [
    ("Ancient (pre-500 CE)", [
        r"\bancient\b", r"\bclassical\b", r"\broman\b", r"\bgreek\b",
        r"\bgreece\b", r"\bbabylon", r"\bassyria", r"\bsumer", r"\begypt",
        r"\bnear east", r"\biron age\b", r"\bbronze age\b", r"\bantiquity\b",
        r"\bpharaoh", r"\bhellenistic\b", r"\bhomer", r"\bperiod\s*\bc?\.\s*[1-4]\d{2}\b",
        r"\b(?:7|8|9)0[0-9]\s*bc", r"\bbce\b", r"\bbc\b",
        r"\b\d{1,2}(?:st|nd|rd|th) century bc",
    ]),
    ("Medieval (500-1500)", [
        r"\bmedieval\b", r"\bmiddle ages?\b", r"\bcrusad", r"\bbyzantine\b",
        r"\bcarolingian\b", r"\bnorman", r"\banglo[- ]saxon", r"\bviking",
        r"\bplantagenet", r"\b(?:6|7|8|9|10|11|12|13|14)\d{2}\b.*\b(?:6|7|8|9|10|11|12|13|14|15)\d{2}\b",
        r"\b\d{1,2}(?:th|st|nd|rd) century\b.*\b(?:medieval|early|high|late)",
        r"\bblack death\b", r"\bplantagen", r"\bfeudal", r"\bmedieval europe\b",
    ]),
    ("Early Modern (1500-1750)", [
        r"\bearly modern\b", r"\b1[5-7]\d{2}\b", r"\brenaissance\b",
        r"\breformation\b", r"\btudor", r"\bstuart", r"\bjacobean\b",
        r"\benlightenment\b", r"\bage of revolution\b", r"\bsixteenth century\b",
        r"\bseventeenth century\b", r"\beighteenth century\b",
        r"\bcolonial america\b", r"\b18(?:00|10|20|30|40|50)\b",
        r"\bhabsburg", r"\bspanish empire\b", r"\bdutch republic\b",
        r"\bottoman\b", r"\bming\b", r"\bedo\b", r"\bmughal\b",
    ]),
    ("Modern (1750-1914)", [
        r"\b18\d{2}\b", r"\b19(?:00|0[0-9]|1[0-3])\b",
        r"\bnineteenth century\b", r"\bvictorian\b", r"\bedwardian\b",
        r"\blong nineteenth century\b", r"\bnapoleon", r"\bindustrial revolution\b",
        r"\bunification\b.*\b(?:german|italian)", r"\babolition\b",
        r"\bnationalism\b", r"\bimperial(?:ism)?\b", r"\bcoloni",
        r"\bbelle epoque\b", r"\bmeiji\b",
    ]),
    ("Contemporary (1914-present)", [
        r"\bworld war\b", r"\bww[12]\b", r"\bfirst world war\b",
        r"\bsecond world war\b", r"\bgreat war\b", r"\bcold war\b",
        r"\binterwar\b", r"\bnazi\b", r"\bfascis", r"\bcommunis",
        r"\bsoviet\b", r"\bweimar\b", r"\bholoc", r"\bdecolon",
        r"\bpost[- ]?war\b", r"\b1914\b", r"\b1939\b", r"\b1945\b",
        r"\b19[2-9]\d\b", r"\b20\d{2}\b", r"\btwentieth century\b",
        r"\btwenty[- ]first century\b", r"\bcontemporary\b", r"\bmodern world\b",
    ]),
]


def detect_period(text: str) -> str:
    matches = [name for name, pats in PERIOD_PATTERNS if any(re.search(p, text) for p in pats)]
    if not matches:
        return "Unspecified period"
    if len(matches) == 1:
        return matches[0]
    # multi-period: prefer the latest because most multi-period modules say "from X to Y"
    return matches[-1]


# ---------------------------------------------------------------------------
# Thematic detection (tier 3)
# ---------------------------------------------------------------------------

THEME_PATTERNS = [
    ("Military & War", [
        r"\bwar\b", r"\bmilitary\b", r"\bbattle", r"\bnavy\b", r"\bnaval\b",
        r"\bsoldier", r"\bcombat", r"\barmy\b", r"\bweapons?\b", r"\bstrategic\b",
        r"\bgeopolit", r"\bdefen[cs]e\b", r"\bnuclear\b.*\bweapon",
        r"\binsurgenc", r"\bguerrilla", r"\bgenocide\b", r"\bholoc",
        r"\bcrusad", r"\bvietnam war\b", r"\bworld war\b", r"\bcivil war\b",
    ]),
    ("Imperial & Colonial", [
        r"\bempire\b", r"\bimperial", r"\bcoloni", r"\bdecolon",
        r"\bindian ocean\b", r"\bslave trade\b", r"\bplantation\b",
        r"\branscatlantic\b", r"\bsettler\b", r"\bpostcolonial\b",
    ]),
    ("Religious", [
        r"\breligio", r"\bchurch", r"\bchristian", r"\bcatholic", r"\bprotest",
        r"\bislam", r"\bmuslim", r"\bjew(?:ish|s)?\b", r"\bjudais", r"\bbuddh",
        r"\bhindu", r"\bsikh", r"\bjain", r"\bzoroastr", r"\bspiritu",
        r"\bmonastic", r"\bsaint", r"\bheres", r"\binquisition\b",
        r"\breformation\b", r"\bbiblical\b", r"\btheolog", r"\bsuf",
    ]),
    ("Economic & Social", [
        r"\beconomi", r"\bfinanc", r"\bbank", r"\btrade\b", r"\bcommerce\b",
        r"\bindustrial", r"\bfactor[yi]", r"\blabour\b", r"\blabor\b",
        r"\bworking class\b", r"\bpeasant", r"\bagrarian", r"\bagricultur",
        r"\bcapital", r"\bmarket", r"\bguild", r"\bartisan", r"\bproperty\b",
        r"\bpoverty\b", r"\bwelfare\b", r"\bpublic health\b", r"\bcrisis\b",
        r"\bgrowth\b", r"\bdevelopment\b", r"\bgrain\b", r"\bcrop",
        r"\bliving standards\b", r"\binequality\b", r"\bsocial history\b",
        r"\bfamily\b", r"\bhousehold", r"\bdemograph",
    ]),
    ("Cultural & Intellectual", [
        r"\bcultur", r"\bintellect", r"\bideas?\b", r"\bphilosoph",
        r"\bliterar", r"\benlighten", r"\bromantic", r"\bart history",
        r"\bvisual", r"\bmusic", r"\btheatre\b", r"\btheater\b", r"\bfilm",
        r"\bmedia\b", r"\bprint culture\b", r"\bbook", r"\breading",
        r"\beducation\b", r"\buniversit", r"\bscholar", r"\brenais",
        r"\bhumanism", r"\bclassicism", r"\bmodernism\b",
    ]),
    ("Political & Diplomatic", [
        r"\bpolitic", r"\bdiplom", r"\bgovernment\b", r"\bstate-?build",
        r"\bnation[- ]?state\b", r"\brevolution", r"\bdemocrac",
        r"\bauthoritar", r"\btotalitar", r"\bdictator", r"\bregime",
        r"\bparliament", r"\bcourt politics\b", r"\bmonarch", r"\bdynasty\b",
        r"\bconstitution", r"\bcitizenship\b", r"\bsuffrage\b", r"\bvote\b",
        r"\bideolog", r"\bnationalism\b",
    ]),
    ("Gender & Sexuality", [
        r"\bgender\b", r"\bwomen\b", r"\bwoman\b", r"\bmasculin",
        r"\bfeminin", r"\bsexualit", r"\bsexual\b", r"\bqueer\b",
        r"\blgbt", r"\bhomosex", r"\bfemini", r"\bpatriarch",
    ]),
    ("Race & Ethnicity", [
        r"\brace\b", r"\bracial\b", r"\bracism\b", r"\bethnic", r"\bblack\b",
        r"\bafrican[- ]american", r"\bjim crow\b", r"\bsegregation\b",
        r"\bslaver", r"\bhuman rights\b.*\brac", r"\bdiaspora\b",
        r"\bindigen", r"\baboriginal\b",
    ]),
    ("Science Technology & Medicine", [
        r"\bscience\b", r"\bscientif", r"\btechnolog", r"\bmedic",
        r"\bdisease\b", r"\bepidem", r"\bplague\b", r"\bhealth\b",
        r"\bpsychiatr", r"\bpsycholog.*\bhistory", r"\binnovat",
        r"\binvent", r"\bengineer", r"\bnatural philosophy\b", r"\balchem",
        r"\bastronom", r"\bastrolog", r"\bmathemat", r"\bbiolog",
        r"\bphysic.*\bhistory", r"\bbody\b", r"\bsurgery\b",
    ]),
    ("Environmental", [
        r"\benviron", r"\bclimat", r"\becolog", r"\bnature\b",
        r"\bnatural world\b", r"\banimals?\b", r"\blandscape\b",
        r"\bsustainab", r"\bdrought", r"\bfamine\b", r"\bdisaster",
    ]),
    ("Legal & Constitutional", [
        r"\blegal\b", r"\blaw\b", r"\bconstitution", r"\bjurisprud",
        r"\bcourts?\b", r"\bjudicial\b", r"\btrial\b", r"\bcrime\b",
        r"\bcriminal\b", r"\bpunishment\b",
    ]),
    ("Migration & Mobility", [
        r"\bmigrat", r"\bemigrat", r"\bimmigrat", r"\brefuge", r"\bdiaspora\b",
        r"\bexile\b", r"\btravel", r"\bmobility\b",
    ]),
    ("Urban & Spatial", [
        r"\burban\b", r"\bcity\b", r"\bcities\b", r"\btown\b",
        r"\bgeograph", r"\bspatial\b", r"\bmaps?\b", r"\bcartograph",
    ]),
    ("Public History & Heritage", [
        r"\bpublic history\b", r"\bheritage\b", r"\bmuseum", r"\barchive",
        r"\bmemory\b", r"\bcommemor", r"\boral history\b",
    ]),
    ("Methodology & Theory", [
        r"\bhistoriograph", r"\bphilosophy of history\b", r"\bhistorical method",
        r"\bdisciplines? of history\b", r"\bapproaches\b", r"\btheory\b",
        r"\bsources?\b", r"\bdigital history\b", r"\bdissertation\b",
        r"\bresearch methods?\b",
    ]),
]


def detect_theme(text: str, dept: str) -> str:
    dept_l = dept.lower() if dept else ""
    if "warstud" in dept_l.replace(" ", ""):
        return "Military & War"
    if "econhist" in dept_l.replace(" ", ""):
        # fall through but bias if no theme match
        pass
    matches = [name for name, pats in THEME_PATTERNS if any(re.search(p, text) for p in pats)]
    if not matches:
        return "General / Multiple"
    return matches[0]


# ---------------------------------------------------------------------------
# Main entry
# ---------------------------------------------------------------------------

def classify(title: str, summary: str, dept: str):
    text = f"{title} {summary}".lower()
    region = detect_region(text)
    if region == "Methodology & Theory":
        period = "Methodology"
    else:
        period = detect_period(text)
    theme = detect_theme(text, dept)
    sub = title.strip()
    return region, period, theme, sub
