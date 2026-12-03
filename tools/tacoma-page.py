# Tacoma location page: the same design and sections as the homepage (the Bellevue page), with Tacoma's
# own phone number and city name. Runs from scripts/stage.mjs after tracking and the review widget are
# injected, so it starts from the finished staged homepage.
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


home = read(os.path.join(STAGE, "index.html"))
s = home

# 1. Asset paths: the homepage uses paths relative to the site root; this page is two folders deep.
s = re.sub(r'((?:href|src|poster|data-[a-z-]+)=")((?:assets|css|js|vendor)/|favicon\.ico|apple-touch-icon\.png)', r'\1/\2', s)
s = re.sub(r'(srcset="[^"]*")', lambda m: re.sub(r'(^srcset="|,\s*)(assets/)', r'\1/\2', m.group(1)), s)
s = s.replace("<script defer src=\"vendor/", "<script defer src=\"/vendor/")

# 2. Address of this page.
s = must(s, f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}{PATH}">')
s = must(s, f'og:url" content="{SITE}/">', f'og:url" content="{SITE}{PATH}">')

# 3. Structured data: a Tacoma LocalBusiness with the Tacoma number.
ld = {"@context": "https://schema.org", "@type": "GeneralContractor",
      "name": "Puget Sound Builders & Renovation - Tacoma", "url": SITE + PATH, "telephone": TAC_TEL,
      "email": "Office@pugetsoundbnr.com", "image": SITE + "/assets/og.jpg",
      "address": {"@type": "PostalAddress", "addressLocality": "Tacoma", "addressRegion": "WA", "addressCountry": "US"},
      "areaServed": ["Tacoma, WA", "Pierce County, WA", "South Sound"],
      "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}}
s, n = re.subn(r'<script type="application/ld\+json">\s*\{[^<]*"PostalAddress"[^<]*</script>',
               '<script type="application/ld+json">' + json.dumps(ld) + '</script>', s, count=1)
if n != 1: raise SystemExit("tacoma-page: homepage LocalBusiness JSON-LD not found")

# 4. Footer address (the Bellevue office and its Google Maps link) becomes the Tacoma service line.
s, n = re.subn(r'<a href="https://maps\.app\.goo\.gl/[^"]+"[^>]*>11170 NE 10th St, Bellevue, WA 98004</a>', 'Serving Tacoma and Pierce County', s)
if n != 1: raise SystemExit("tacoma-page: footer address not found")

# 5. Map: Tacoma instead of the Bellevue office pin.
s, n = re.subn(r'(<iframe src=")https://www\.google\.com/maps/embed\?[^"]+(")',
               r'\1https://www.google.com/maps?q=Tacoma,+WA&z=12&output=embed\2', s)
if n != 1: raise SystemExit("tacoma-page: map iframe not found")

# 6. Local copy that is specific to Bellevue.
s = must(s, "Bellevue homes range from mid-century houses to newer builds", "Tacoma homes range from early 1900s Craftsman houses to newer builds")
s = s.replace("The Eastside", "Pierce County").replace("the Eastside", "the South Sound").replace("Eastside", "South Sound")
s = s.replace("Bellevue", "Tacoma")
s = s.replace('name="origin_city" value="General"', 'name="origin_city" value="Tacoma"')

# 7. Phone: the Tacoma number everywhere on this page.
s = swap_phone(s)

for left in (MAIN_TXT, MAIN_TEL, "Bellevue"):
    if left in s: raise SystemExit(f"tacoma-page: {left!r} still on the Tacoma page")
write(os.path.join(STAGE, "service-areas", "tacoma", "index.html"), s)

# Tacoma blog post: Tacoma phone number.
blog = os.path.join(STAGE, "blog", "general-contractor-tacoma-wa", "index.html")
if os.path.exists(blog):
    b = read(blog)
    write(blog, swap_phone(b))
print("tacoma-page: service-areas/tacoma built from the homepage; Tacoma number", TAC_TXT)
