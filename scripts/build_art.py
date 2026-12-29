#!/usr/bin/env python3
"""Builds the static artwork in assets/. Edit the text here, then run:

    python scripts/build_art.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from theme import BLUE, BORDER, CARD, CYAN, INK, MONO, MUTED, SANS, svg, text

ASSETS = Path(__file__).resolve().parent.parent / "assets"

TYPED = [
    "Laravel, PHP and MySQL platforms",
    "Expanding into Java Spring + React",
    "Invoice and PDF report automation",
    "REST APIs and WhatsApp workflows",
]


def typing_line(x, y, size):
    """Typewriter loop in SMIL, so it runs inside an <img> without any script."""
    char_w = size * 0.6
    seconds = 4.0
    total = seconds * len(TYPED)
    out = []
    for i, phrase in enumerate(TYPED):
        width = round(len(phrase) * char_w, 1)
        start = i * seconds
        # (time, visible characters): type, hold, erase.
        frames = [(0.0, 0)]
        n = len(phrase)
        frames += [(start + 1.6 * k / n, k) for k in range(n + 1)]
        frames += [(start + 3.3 + 0.6 * (n - k) / n, k) for k in range(n - 1, -1, -1)]
        times, widths = [], []
        for t, k in frames:
            key = round(t / total, 5)
            if times and key <= times[-1]:
                widths[-1] = round(k * char_w, 1)
                continue
            times.append(key)
            widths.append(round(k * char_w, 1))
        key_times = ";".join(str(t) for t in times)
        values = ";".join(str(w) for w in widths)
        cursor_x = ";".join(str(round(x + w + 2, 1)) for w in widths)
        timing = f'keyTimes="{key_times}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"'
        shown = ";".join("1" if j == i else "0" for j in range(len(TYPED)))
        slots = ";".join(str(j / len(TYPED)) for j in range(len(TYPED)))
        first = width if i == 0 else 0
        out.append(
            f'<clipPath id="type{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="{first}">'
            f'<animate attributeName="width" values="{values}" {timing}/></rect></clipPath>'
            f'<text x="{x}" y="{y}" clip-path="url(#type{i})" font-family="{MONO}" font-size="{size}" '
            f'fill="{CYAN}" textLength="{width}" lengthAdjust="spacingAndGlyphs">{escape(phrase)}</text>'
            f'<rect x="{x + first + 2}" y="{y - size + 2}" width="2" height="{size + 2}" fill="{CYAN}" '
            f'opacity="{1 if i == 0 else 0}">'
            f'<animate attributeName="x" values="{cursor_x}" {timing}/>'
            f'<animate attributeName="opacity" values="{shown}" keyTimes="{slots}" calcMode="discrete" '
            f'dur="{total}s" repeatCount="indefinite"/></rect>'
        )
    return "".join(out)


def backdrop(w, h):
    grid = "".join(f'<path d="M{x} 0V{h}"/>' for x in range(40, w, 40))
    grid += "".join(f'<path d="M0 {y}H{w}"/>' for y in range(40, h, 40))
    return f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#04070f"/><stop offset="1" stop-color="#0a1428"/></linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{BLUE}" stop-opacity=".35"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
<g stroke="#12203a" stroke-width="1" opacity=".55">{grid}</g>
<circle cx="{w - 120}" cy="40" r="240" fill="url(#glow)"><animate attributeName="opacity" values=".55;1;.55" dur="7s" repeatCount="indefinite"/></circle>
<rect width="{w}" height="4" fill="url(#accent)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{BORDER}"/>"""


def hero():
    w, h = 880, 340
    code = [
        [("const ", BLUE), ("developer", INK), (" = {", MUTED)],
        [("  name: ", MUTED), ('"Selva N"', CYAN)],
        [("  backend: ", MUTED), ('["Laravel", "Spring"]', CYAN)],
        [("  frontend: ", MUTED), ('"React"', CYAN)],
        [("  database: ", MUTED), ('"MySQL"', CYAN)],
        [("  focus: ", MUTED), ('"automation"', CYAN)],
        [("};", MUTED)],
    ]
    lines = "".join(
        f'<text x="560" y="{122 + i * 25}" xml:space="preserve" font-family="{MONO}" font-size="13.5">'
        + "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in parts)
        + "</text>"
        for i, parts in enumerate(code)
    )
    body = (
        backdrop(w, h)
        + text(48, 68, "CHENNAI, INDIA", 13, CYAN, 600, MONO, spacing=3)
        + text(46, 136, "Selva N", 62, INK, 700)
        + f'<text x="48" y="178" font-family="{SANS}" font-size="28" font-weight="600" fill="url(#accent)">Full Stack Developer</text>'
        + text(48, 225, "&gt;", 17, BLUE, 700, MONO, raw=True)
        + typing_line(70, 225, 17)
        + text(48, 275, "I build healthcare operations software", 16, MUTED)
        + text(48, 299, "that replaces manual work.", 16, MUTED)
        + f'<rect x="536" y="62" width="300" height="234" rx="12" fill="{CARD}" stroke="{BORDER}"/>'
        + f'<circle cx="558" cy="83" r="5" fill="#1e3a5f"/><circle cx="576" cy="83" r="5" fill="{BLUE}"/><circle cx="594" cy="83" r="5" fill="{CYAN}"/>'
        + text(816, 88, "developer.js", 12, MUTED, 400, MONO, anchor="end")
        + lines
    )
    return svg(w, h, "Selva N, Full Stack Developer in Chennai, India. I build healthcare operations software that replaces manual work.", body)


def hero_mobile():
    w, h = 420, 330
    body = (
        backdrop(w, h)
        + text(28, 58, "CHENNAI, INDIA", 13, CYAN, 600, MONO, spacing=3)
        + text(26, 122, "Selva N", 58, INK, 700)
        + f'<text x="28" y="164" font-family="{SANS}" font-size="28" font-weight="600" fill="url(#accent)">Full Stack Developer</text>'
        + text(28, 216, "&gt;", 16, BLUE, 700, MONO, raw=True)
        + typing_line(46, 216, 16)
        + text(28, 266, "I build healthcare operations", 18, MUTED)
        + text(28, 292, "software that replaces manual work.", 18, MUTED)
    )
    return svg(w, h, "Selva N, Full Stack Developer in Chennai, India.", body)


JOURNEY = [
    ("JUN 2025", "Intern Software Developer", "Laravel + MySQL"),
    ("JAN 2026", "Executive Software Developer", "Athulya Senior Care"),
    ("NOW", "NextGen AL platform", "Java Spring + React"),
]
JOURNEY_ALT = (
    "Career timeline: Intern Software Developer from June 2025, Executive Software Developer "
    "from January 2026, now building the NextGen AL platform with Java Spring and React."
)


def node(x, y, live):
    ring = (
        f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{CYAN}">'
        '<animate attributeName="r" values="9;18" dur="2s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle>'
        if live else ""
    )
    return ring + f'<circle cx="{x}" cy="{y}" r="9" fill="{CARD}" stroke="{CYAN}" stroke-width="3"/>'


def journey():
    w, h = 880, 160
    body = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>',
            f'<path d="M150 52H730" stroke="{BLUE}" stroke-width="3"/>']
    for i, (when, role, detail) in enumerate(JOURNEY):
        x = 150 + i * 290
        body.append(node(x, 52, i == 2))
        body.append(text(x, 93, when, 13, CYAN, 700, MONO, anchor="middle", spacing=2))
        body.append(text(x, 118, role, 17, INK, 600, anchor="middle"))
        body.append(text(x, 140, detail, 14, MUTED, anchor="middle"))
    return svg(w, h, JOURNEY_ALT, "".join(body))


def journey_mobile():
    w, h = 420, 290
    body = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{CARD}" stroke="{BORDER}"/>',
            f'<path d="M36 48V228" stroke="{BLUE}" stroke-width="3"/>']
    for i, (when, role, detail) in enumerate(JOURNEY):
        y = 48 + i * 90
        body.append(node(36, y, i == 2))
        body.append(text(68, y - 8, when, 13, CYAN, 700, MONO, spacing=2))
        body.append(text(68, y + 17, role, 19, INK, 600))
        body.append(text(68, y + 40, detail, 16, MUTED))
    return svg(w, h, JOURNEY_ALT, "".join(body))


PROJECTS = [
    ("card-nextgen.svg", "NextGen AL", "Management System", "IN PROGRESS",
     ["Next-generation assisted living platform", "with a decoupled architecture: backend", "and frontend in separate repositories."],
     ["Java", "Spring", "React"], "Athulya Senior Care  |  private"),
    ("card-assisted-living.svg", "Assisted Living", "Management System", "INTERNAL",
     ["Admissions, care planning, medication,", "staff operations and reporting, with", "automated engagement reports and invoicing."],
     ["Laravel", "PHP", "MySQL", "jQuery"], "Athulya Senior Care  |  private"),
    ("card-home-care.svg", "Home Care", "Management System", "INTERNAL",
     ["Leads, services, billing, operations and", "revenue tracking, with dashboards for", "revenue, invoices and service analytics."],
     ["Laravel", "PHP", "MySQL", "jQuery"], "Athulya Senior Care  |  private"),
    ("card-portfolio.svg", "Developer Portfolio", "Personal website", "LIVE",
     ["Responsive site with light and dark", "themes, animated sections and an", "interactive terminal."],
     ["HTML", "CSS", "JavaScript"], "Open source  |  selva2807.netlify.app"),
]


def project(title, kind, status, lines, chips, footer):
    w, h = 400, 260
    pill_w = len(status) * 8 + 22
    body = [
        f'<defs><linearGradient id="top" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>',
        f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{CARD}"/><rect width="{w}" height="4" fill="url(#top)"/></g>',
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}"/>',
        text(24, 46, title, 22, INK, 700),
        text(24, 70, kind, 14, MUTED),
        f'<rect x="{w - 24 - pill_w}" y="28" width="{pill_w}" height="24" rx="12" fill="#0c2536" stroke="{CYAN}" stroke-opacity=".5"/>',
        text(w - 24 - pill_w / 2, 44, status, 11, CYAN, 700, MONO, anchor="middle"),
    ]
    body += [text(24, 108 + i * 22, line, 14.5, INK) for i, line in enumerate(lines)]
    x = 24
    for chip in chips:
        cw = len(chip) * 7.8 + 20
        body.append(f'<rect x="{x}" y="176" width="{cw}" height="26" rx="6" fill="#0f1c33" stroke="{BORDER}"/>')
        body.append(text(x + cw / 2, 193, chip, 12.5, CYAN, 500, MONO, anchor="middle"))
        x += cw + 8
    body.append(f'<path d="M24 222H{w - 24}" stroke="{BORDER}"/>')
    body.append(text(24, 244, footer, 12, MUTED, 400, MONO))
    alt = f"{title} {kind}. {' '.join(lines)} Built with {', '.join(chips)}."
    return svg(w, h, alt, "".join(body))


def divider():
    body = (
        f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="880" y2="0">'
        f'<stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/>'
        f'<stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>'
        '<rect y="5" width="880" height="2" fill="url(#g)"/>'
    )
    return svg(880, 12, "", body)


def main():
    ASSETS.mkdir(exist_ok=True)
    files = {
        "hero.svg": hero(),
        "hero-mobile.svg": hero_mobile(),
        "journey.svg": journey(),
        "journey-mobile.svg": journey_mobile(),
        "divider.svg": divider(),
    }
    files.update({name: project(*rest) for name, *rest in PROJECTS})
    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote {len(files)} files to {ASSETS}")


if __name__ == "__main__":
    main()
