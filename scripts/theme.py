"""Colours, fonts and SVG helpers shared by the artwork and stats generators."""
from xml.sax.saxutils import escape, quoteattr

CARD = "#0b1220"
BORDER = "#1e3a5f"
BLUE = "#3b82f6"
CYAN = "#22d3ee"
INK = "#e6edf7"
MUTED = "#8fa3bf"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"


def text(x, y, value, size, fill=INK, weight=400, family=SANS, anchor="start", spacing=0, raw=False):
    content = value if raw else escape(value)
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{extra}>{content}</text>'
    )


def svg(w, h, label, body):
    role = f'role="img" aria-label={quoteattr(label)}' if label else 'aria-hidden="true"'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {role}>{body}</svg>\n'
