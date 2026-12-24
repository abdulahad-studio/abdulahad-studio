#!/usr/bin/env python3
"""Regenerate the living parts of Abdul Ahad's GitHub profile.

Runs daily at 18:00 UTC (22:00 Asia/Dubai) from GitHub Actions:
- assets/d2-contributions.svg : real contribution graph (public data)
- assets/d4-branch-time.svg   : branch timeline with today's date
- assets/status.svg           : live checks for Sob Seba + Strangerly BD
Only Python's standard library is used.
"""
import datetime
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
USER = "abdulahad-studio"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
DUBAI = datetime.timezone(datetime.timedelta(hours=4))

CSS = """
text{font-family:%s}
@keyframes pulse{0%%{opacity:1}50%%{opacity:.35}100%%{opacity:1}}
@keyframes cell{0%%,100%%{opacity:.82}50%%{opacity:1}}
@keyframes travel{0%%{offset-distance:0%%}50%%{offset-distance:100%%}100%%{offset-distance:0%%}}
.pulse{animation:pulse 1.6s ease-in-out infinite}
""" % FONT

DEFS = """
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset=".55" stop-color="#101736"/><stop offset="1" stop-color="#071a12"/></linearGradient>
<radialGradient id="glowB" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#388bfd" stop-opacity=".5"/><stop offset="1" stop-color="#388bfd" stop-opacity="0"/></radialGradient>
<radialGradient id="glowG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3fb950" stop-opacity=".45"/><stop offset="1" stop-color="#3fb950" stop-opacity="0"/></radialGradient>
<style>%s</style>
</defs>
<rect width="1200" height="540" rx="28" fill="url(#bg)"/>
""" % CSS


def svg(body, title):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="540" '
        'viewBox="0 0 1200 540" role="img" aria-label="%s"><title>%s</title>%s%s</svg>'
        % (title, title, DEFS, body)
    )


def header(kicker, title, sub):
    return (
        '<text x="64" y="78" font-size="21" letter-spacing="5" font-weight="800" fill="#3fb950">%s</text>'
        '<text x="62" y="148" font-size="68" font-weight="800" fill="#f0f6fc">%s</text>'
        '<text x="64" y="192" font-size="26" fill="#9fb0c3">%s</text>' % (kicker, title, sub)
    )


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "abdulahad-profile-updater"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


def contribution_levels():
    """Return list of (date, level) from the public contributions page."""
    try:
        _, html = fetch("https://github.com/users/%s/contributions" % USER)
    except Exception:
        return []
    cells = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not cells:
        cells = re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
        cells = [(d, l) for l, d in cells]
    return sorted(cells)


def make_d2(now):
    cells = contribution_levels()
    colors = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    weeks = {}
    total_active = 0
    for date_s, level_s in cells:
        d = datetime.date.fromisoformat(date_s)
        monday = d - datetime.timedelta(days=d.weekday())
        weeks.setdefault(monday, {})[d.weekday()] = int(level_s)
        if int(level_s) > 0:
            total_active += 1
    mondays = sorted(weeks)[-40:]
    rects = []
    x0, y0, step, size = 72, 248, 26, 20
    for wi, monday in enumerate(mondays):
        for dow in range(7):
            level = weeks[monday].get(dow, 0)
            delay = -((wi * 7 + dow) % 24) * 0.12
            rects.append(
                '<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="%s" '
                'style="animation:cell 3s ease-in-out %.2fs infinite"/>'
                % (x0 + wi * step, y0 + dow * step, size, size, colors[min(level, 4)], delay)
            )
    note = (
        "%d active days in the last year · updated %s (Dubai)"
        % (total_active, now.strftime("%d %b %Y"))
        if cells
        else "Contribution data refreshes daily at 10 PM Dubai time"
    )
    body = (
        '<circle cx="1080" cy="60" r="320" fill="url(#glowG)"/>'
        + header("2D · CONTRIBUTION POSTER", "Abdul Ahad", "The green squares are real work, refreshed every night")
        + "".join(rects)
        + '<text x="72" y="492" font-size="23" fill="#9fb0c3">%s</text>' % note
    )
    return svg(body, "2D — Abdul Ahad contribution graph")


def make_d4(now):
    today = now.strftime("%d %b %Y")
    body = (
        '<circle cx="1080" cy="60" r="320" fill="url(#glowB)"/>'
        + header("4D · BRANCH OF TIME", "Abdul Ahad", "One branch, from first song to live products")
        + """
<path d="M90 420 L1110 420" fill="none" stroke="#58a6ff" stroke-width="5" stroke-linecap="round"/>
<path d="M90 420 C360 420 430 292 700 292 L1110 292" fill="none" stroke="#3fb950" stroke-width="5" stroke-linecap="round"/>
<circle cx="90" cy="420" r="13" fill="#58a6ff"/>
<circle cx="430" cy="356" r="13" fill="#3fb950" class="pulse"/>
<circle cx="700" cy="292" r="13" fill="#3fb950" class="pulse"/>
<circle cx="1110" cy="292" r="14" fill="#f78166" class="pulse"/>
<circle cx="1110" cy="420" r="13" fill="#58a6ff"/>
<text x="90" y="472" font-size="24" fill="#9fb0c3">2021 · music begins</text>
<text x="560" y="252" font-size="24" fill="#9fb0c3">2026 · Sob Seba + Strangerly BD live</text>
<text x="1110" y="252" text-anchor="end" font-size="24" font-weight="800" fill="#f78166">NEXT</text>
<text x="1110" y="472" text-anchor="end" font-size="24" fill="#9fb0c3">today · %s</text>
<text x="64" y="532" font-size="21" fill="#7d8590">Auto-updated daily at 10:00 PM Asia/Dubai · Abu Dhabi ↔ Feni</text>
""" % today
    )
    return svg(body, "4D — Abdul Ahad branch of time")


def check_live(url):
    try:
        status, _ = fetch(url, timeout=25)
        return 200 <= status < 400
    except Exception:
        return False


def make_status(now):
    sites = [
        ("সব সেবা · Sob Seba", "2,351 Bangladeshi websites", "https://abdulahad-studio.github.io/sob-seba/"),
        ("Strangerly BD", "Anonymous stranger chat for Bangladesh", "https://strangerly-bd.onrender.com"),
    ]
    cards = []
    for i, (name, desc, url) in enumerate(sites):
        live = check_live(url)
        x = 64 + i * 556
        color = "#3fb950" if live else "#f85149"
        label = "LIVE" if live else "CHECKING"
        cards.append(
            '<rect x="%d" y="238" width="516" height="170" rx="22" fill="#0d1117" stroke="#30363d"/>'
            '<text x="%d" y="300" font-size="30" font-weight="800" fill="#f0f6fc">%s</text>'
            '<text x="%d" y="340" font-size="22" fill="#9fb0c3">%s</text>'
            '<circle cx="%d" cy="376" r="10" fill="%s" class="pulse"/>'
            '<text x="%d" y="385" font-size="23" font-weight="800" fill="%s">%s</text>'
            % (x, x + 30, name, x + 30, desc, x + 40, color, x + 62, color, label)
        )
    body = (
        '<circle cx="1080" cy="60" r="320" fill="url(#glowG)"/>'
        + header("LIVE STATUS", "Checked Tonight", "Both products are checked automatically every night")
        + "".join(cards)
        + '<text x="64" y="486" font-size="23" fill="#9fb0c3">Last checked %s · 10:00 PM Asia/Dubai</text>'
        % now.strftime("%d %b %Y")
    )
    return svg(body, "Abdul Ahad live product status")


def main():
    os.makedirs(ASSETS, exist_ok=True)
    now = datetime.datetime.now(DUBAI)
    outputs = {
        "d2-contributions.svg": make_d2(now),
        "d4-branch-time.svg": make_d4(now),
        "status.svg": make_status(now),
    }
    for name, content in outputs.items():
        with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
            fh.write(content)
        print("wrote", name, len(content))


if __name__ == "__main__":
    main()
