# Service pages (/our-services/ and every page under it) and the Contact page: show the Tacoma number next to the Bellevue
# number, each with its city written above it. Runs from scripts/stage.mjs on the staged pages.
import io, os, re, sys

STAGE = sys.argv[1] if len(sys.argv) > 1 else "build/stage"
B_TXT, B_TEL = "(425) 696-7586", "+14256967586"
T_TXT, T_TEL = "(360) 505-4753", "+13605054753"

CSS = ("<style>/* two office numbers (service-phones.py) */"
       ".ph-lbl{display:block;font-size:.62em;line-height:1.1;letter-spacing:.08em;text-transform:uppercase;opacity:.72;font-family:inherit;font-weight:600}"
       ".ph-num{display:block;line-height:1.15}"
       ".ph-pair{display:inline-flex;flex-wrap:wrap;gap:10px}"
       ".btn.ph-btn{flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;padding-top:8px;padding-bottom:8px}"
       ".lead__tels{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}.lead__tels .lead__tel{margin-top:0}"
       ".lead__tel .ph-txt{display:flex;flex-direction:column}.lead__tel .ph-lbl{font-size:.42em}"
       ".dock__phone .dock__label{display:flex;flex-direction:column;align-items:flex-start;line-height:1.05}.dock__phone .ph-lbl{font-size:.6em}"
       ".foot__contact a.ph-stack{display:inline-flex;flex-direction:column;align-items:flex-start}.foot__contact .ph-lbl{font-size:.72em;margin-bottom:2px}"
       ".mbar.mbar--2{grid-template-columns:1fr 1fr 1.5fr;gap:6px}.mbar--2 a.mbar__book{font-size:.88rem;gap:6px;white-space:nowrap}.mbar--2 a.mbar__book svg{width:17px;height:17px}.mbar--2 a.ph-call{flex-direction:column;gap:0;font-size:.9rem;line-height:1.1}"
       ".mbar--2 a.ph-call .ph-lbl{font-size:.7rem}"
       "</style>")


def lbl(city, num): return f'<span class="ph-lbl">{city}</span><span class="ph-num">{num}</span>'


def convert(s, where):
    n0 = s.count(B_TEL)
    # Hero / CTA ghost button: "Call (425) ..." becomes two labelled buttons.
    s = s.replace(f'<a class="btn btn--ghost" href="tel:{B_TEL}">call {B_TXT}</a>', f'<a class="btn btn--ghost" href="tel:{B_TEL}">Call {B_TXT}</a>')
    s = s.replace(f'<a class="btn btn--ghost" href="tel:{B_TEL}">Call {B_TXT}</a>',
                  f'<span class="ph-pair"><a class="btn btn--ghost ph-btn" href="tel:{B_TEL}">{lbl("Bellevue", B_TXT)}</a>'
                  f'<a class="btn btn--ghost ph-btn" href="tel:{T_TEL}">{lbl("Tacoma", T_TXT)}</a></span>')
    # Gold call button beside the form.
    s = re.sub(r'<a class="lead__tel" href="tel:\+14256967586">(<svg.*?</svg>)<span>\(425\) 696-7586</span></a>',
               lambda m: (f'<div class="lead__tels"><a class="lead__tel" href="tel:{B_TEL}">{m.group(1)}<span class="ph-txt">{lbl("Bellevue", B_TXT)}</span></a>'
                          f'<a class="lead__tel" href="tel:{T_TEL}">{m.group(1)}<span class="ph-txt">{lbl("Tacoma", T_TXT)}</span></a></div>'), s, flags=re.S)
    # Desktop navigation pill.
    s = s.replace(f'<a class="dock__item dock__phone" data-opt href="tel:{B_TEL}" data-tip="Call the office"><span class="dock__label">{B_TXT}</span></a>',
                  f'<a class="dock__item dock__phone" data-opt href="tel:{B_TEL}" data-tip="Call Bellevue"><span class="dock__label">{lbl("Bellevue", B_TXT)}</span></a>'
                  f'<a class="dock__item dock__phone" data-opt href="tel:{T_TEL}" data-tip="Call Tacoma"><span class="dock__label">{lbl("Tacoma", T_TXT)}</span></a>')
    # Footer contact list.
    s = s.replace(f'<li><a href="tel:{B_TEL}">{B_TXT}</a></li>',
                  f'<li><a class="ph-stack" href="tel:{B_TEL}">{lbl("Bellevue", B_TXT)}</a></li><li><a class="ph-stack" href="tel:{T_TEL}">{lbl("Tacoma", T_TXT)}</a></li>')
    # Phone bar at the bottom on mobile: one call button per office.
    s, n = re.subn(r'<nav class="mbar" aria-label="Quick contact">\s*<a href="tel:\+14256967586">(<svg.*?</svg>)Call</a>',
                   lambda m: (f'<nav class="mbar mbar--2" aria-label="Quick contact">\n  <a class="ph-call" href="tel:{B_TEL}"><span class="ph-lbl">Bellevue</span>Call</a>'
                              f'\n  <a class="ph-call" href="tel:{T_TEL}"><span class="ph-lbl">Tacoma</span>Call</a>'), s, count=1, flags=re.S)
    # Form error text and numbers inside sentences.
    s = s.replace(f"Please call {B_TXT}.", f"Please call Bellevue {B_TXT} or Tacoma {T_TXT}.")
    s = s.replace(f"Prefer to talk? Call {B_TXT}.", f"Prefer to talk? Call Bellevue {B_TXT} or Tacoma {T_TXT}.")
    s = s.replace(f'<a href="tel:{B_TEL}">{B_TXT}</a>',
                  f'Bellevue <a href="tel:{B_TEL}">{B_TXT}</a> or Tacoma <a href="tel:{T_TEL}">{T_TXT}</a>')
    if f'tel:{T_TEL}"><span class="ph-lbl">' not in s and f'Tacoma <a href="tel:{T_TEL}"' not in s: raise SystemExit(f"service-phones: no phone spot changed on {where}")
    return s.replace("</head>", CSS + "</head>", 1)


pages = [os.path.join(d, "index.html") for d, _, f in os.walk(os.path.join(STAGE, "our-services")) if "index.html" in f]
pages.append(os.path.join(STAGE, "contact-us", "index.html"))   # the Contact page shows both offices too
done = 0
for p in pages:
    if not os.path.exists(p): continue
    s = io.open(p, encoding="utf-8").read()
    if "two office numbers (service-phones.py)" in s: continue
    io.open(p, "w", encoding="utf-8", newline="\n").write(convert(s, os.path.relpath(p, STAGE)))
    done += 1
print(f"service-phones: Bellevue and Tacoma numbers on {done} service pages")
