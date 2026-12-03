# Tacoma location page: the same design and sections as the homepage (the Bellevue page), with its own
# Tacoma copy (content/tacoma-text.md), Tacoma's phone number and city name. The generator writes the page
# to the noindex scratch folder _tacoma-src/; this script runs from scripts/stage.mjs after tracking and the
# review widget are injected, moves it to /service-areas/tacoma/ and removes the scratch folder.
#
# Output: <stage>/service-areas/tacoma/index.html  (replaces the generic city-template page)
# Also:   the Tacoma blog post gets the Tacoma phone number.
# The Tacoma number is used ONLY on these pages. Every other page keeps the main office number.
import io, json, os, re, sys

STAGE = sys.argv[1] if len(sys.argv) > 1 else "build/stage"
SITE = "https://pugetsoundbnr.com"
PATH = "/service-areas/tacoma/"

MAIN_TXT, MAIN_TEL = "(425) 696-7586", "+14256967586"
TAC_TXT, TAC_TEL = "(360) 505-4753", "+13605054753"


def read(p): return io.open(p, encoding="utf-8").read()
def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)


def swap_phone(s):
    return s.replace(MAIN_TXT, TAC_TXT).replace(MAIN_TEL, TAC_TEL).replace("425-696-7586", "360-505-4753")


def must(s, old, new, count=None):
    """Replace and fail the build if the text to replace is gone (the homepage changed)."""
    if old not in s: raise SystemExit(f"tacoma-page: expected text not found: {old[:80]!r}")
    return s.replace(old, new) if count is None else s.replace(old, new, count)


SRC_DIR = os.path.join(STAGE, "_tacoma-src")
s = read(os.path.join(SRC_DIR, "index.html"))

# 1. Asset paths: the homepage uses paths relative to the site root; this page is two folders deep.
s = re.sub(r'((?:href|src|poster|data-[a-z-]+)=")((?:assets|css|js|vendor)/|favicon\.ico|apple-touch-icon\.png)', r'\1/\2', s)
s = re.sub(r'(srcset="[^"]*")', lambda m: re.sub(r'(^srcset="|,\s*)(assets/)', r'\1/\2', m.group(1)), s)
s = s.replace("<script defer src=\"vendor/", "<script defer src=\"/vendor/")

# 2. Address of this page.
s, n1 = re.subn(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}{PATH}">', s, count=1)
s, n2 = re.subn(r'og:url" content="[^"]*">', f'og:url" content="{SITE}{PATH}">', s, count=1)
if n1 != 1 or n2 != 1: raise SystemExit("tacoma-page: canonical or og:url not found")
s = must(s, '<meta name="robots" content="noindex">', '<meta name="robots" content="index, follow">', 1)
s = must(s, "Home Remodeling in Bellevue, WA</h1>", "Construction &amp; Remodeling in Tacoma, WA</h1>")

# 3. Structured data: a Tacoma LocalBusiness with the Tacoma number.
ld = {"@context": "https://schema.org", "@type": "GeneralContractor",
      "@id": SITE + PATH + "#localbusiness", "name": "Puget Sound Builders & Renovation - Tacoma", "url": SITE + PATH, "telephone": TAC_TEL,
      "email": "Office@pugetsoundbnr.com", "image": SITE + "/assets/og.jpg",
      "address": {"@type": "PostalAddress", "streetAddress": "2367 Tacoma Ave S unit 102", "addressLocality": "Tacoma", "addressRegion": "WA", "postalCode": "98402", "addressCountry": "US"},
      "areaServed": ["Tacoma, WA", "Pierce County, WA", "South Sound"],
      "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}}
# FAQ answers come from the copy file, so the schema always matches the questions on the page.
copy = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "tacoma-text.md"))
faq_block = copy.split("## BLOCK 6", 1)[1].split("\n## ", 1)[0]
qa = re.findall(r"(?m)^#### (.+)\n\n(.+)$", faq_block)
if len(qa) < 4: raise SystemExit("tacoma-page: FAQ questions not found in content/tacoma-text.md")
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q.strip(), "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a).replace("**", "").strip()}} for q, a in qa]}
crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
    {"@type": "ListItem", "position": 2, "name": "Service areas", "item": SITE + "/service-areas/"},
    {"@type": "ListItem", "position": 3, "name": "Tacoma", "item": SITE + PATH}]}
ld_html = "".join('<script type="application/ld+json">' + json.dumps(x) + '</script>' for x in (ld, faq_ld, crumbs_ld))
s, n = re.subn(r'<script type="application/ld\+json">\s*\{[^<]*"PostalAddress"[^<]*</script>', lambda m: ld_html, s, count=1)
if n != 1: raise SystemExit("tacoma-page: homepage LocalBusiness JSON-LD not found")

# 4. Footer address (the Bellevue office and its Google Maps link) becomes the Tacoma service line.
s, n = re.subn(r'<a href="https://maps\.app\.goo\.gl/[^"]+"[^>]*>11170 NE 10th St, Bellevue, WA 98004</a>', '<a href="https://www.google.com/maps/search/?api=1&amp;query=Puget+Sound+Builders+%26+Renovation+2367+Tacoma+Ave+S+unit+102+Tacoma+WA+98402" target="_blank" rel="noopener noreferrer">2367 Tacoma Ave S unit 102, Tacoma, WA 98402</a>', s)
if n != 1: raise SystemExit("tacoma-page: footer address not found")


# 6. Shared homepage parts that still name Bellevue or the Eastside (service cards, footer).
s = s.replace("The Eastside", "Pierce County").replace("the Eastside", "the South Sound").replace("Eastside", "South Sound")
s = s.replace("Bellevue", "Tacoma")
s = s.replace('name="origin_city" value="General"', 'name="origin_city" value="Tacoma"')
s, n = re.subn(r'<body(?=[\s>])', '<body data-city="Tacoma" data-phone="' + TAC_TXT + '"', s, count=1)
if n != 1: raise SystemExit("tacoma-page: <body> not found")
# Cache versions: the scratch page sat one folder deep, so the versioning step left its asset links
# without ?v=. Take each asset's version from the homepage, which links the same files.
vers = dict(re.findall(r'"((?:assets|css|js|vendor)/[^"?]+|favicon\.ico|apple-touch-icon\.png)(\?v=[0-9a-f]{8})', read(os.path.join(STAGE, "index.html"))))
vers.update(re.findall(r'((?:assets|css|js|vendor)/[^"?\s,]+)(\?v=[0-9a-f]{8})', read(os.path.join(STAGE, "index.html"))))
s = re.sub(r'(["\s,])/((?:assets|css|js|vendor)/[^"?\s,]+|favicon\.ico|apple-touch-icon\.png)(?=["\s,])', lambda m: m.group(1) + "/" + m.group(2) + vers.get(m.group(2), ""), s)

# 7. Phone: the Tacoma number everywhere on this page.
s = swap_phone(s)

for left in (MAIN_TXT, MAIN_TEL, "Bellevue"):
    if left in s: raise SystemExit(f"tacoma-page: {left!r} still on the Tacoma page")
write(os.path.join(STAGE, "service-areas", "tacoma", "index.html"), s)
import shutil; shutil.rmtree(SRC_DIR)

# Tacoma blog post: Tacoma phone number.
blog = os.path.join(STAGE, "blog", "general-contractor-tacoma-wa", "index.html")
if os.path.exists(blog):
    b = read(blog)
    write(blog, swap_phone(b))
print("tacoma-page: service-areas/tacoma built from the homepage; Tacoma number", TAC_TXT)
