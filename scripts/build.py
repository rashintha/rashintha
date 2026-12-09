#!/usr/bin/env python3
"""Generate the SVG artwork used by the profile README.

Run from the repository root:  python3 scripts/build.py
Outputs light and dark variants into assets/.
"""
import base64
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGOS = ASSETS / "logos"

FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'DejaVu Sans Mono', monospace"

THEMES = {
    "dark": dict(bg="#0d1117", bg2="#161b22", card="#161b22", border="#30363d",
                 text="#e6edf3", muted="#8b949e", line="#30363d", term="#010409"),
    "light": dict(bg="#ffffff", bg2="#f6f8fa", card="#ffffff", border="#d0d7de",
                  text="#1f2328", muted="#59636e", line="#d0d7de", term="#0d1117"),
}
G1, G2, G3 = "#8b5cf6", "#06b6d4", "#22c55e"  # brand gradient
KIND = {  # timeline colour per engagement type
    "now": "#f59e0b",
    "full": "#3b82f6",
    "part": "#22c55e",
    "study": "#a855f7",
}


def esc(s):
    return escape(s, quote=True)


def wrap(text, size, width, factor=0.54):
    """Greedy word wrap using an average glyph-width estimate."""
    limit = max(8, int(width / (size * factor)))
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if len(trial) > limit and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def logo_uri(name):
    data = base64.b64encode((LOGOS / name).read_bytes()).decode()
    return f"data:image/png;base64,{data}"


def write(name, svg):
    (ASSETS / name).write_text(svg, encoding="utf-8")


# --------------------------------------------------------------------------- #
# Banner
# --------------------------------------------------------------------------- #
def banner(theme):
    t = THEMES[theme]
    W, H = 1000, 300
    rnd = random.Random(7)
    nodes = [(rnd.randint(20, W - 20), rnd.randint(20, H - 20)) for _ in range(34)]
    edges = []
    for i, (x1, y1) in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x1) ** 2 + (nodes[j][1] - y1) ** 2)
        for j in near[1:3]:
            if (j, i) not in edges:
                edges.append((i, j))

    net = []
    for k, (i, j) in enumerate(edges):
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        net.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="edge"/>')
    for k, (x, y) in enumerate(nodes):
        net.append(f'<circle cx="{x}" cy="{y}" r="2.6" class="node" style="animation-delay:{(k % 9) * 0.45:.2f}s"/>')
    for k, (i, j) in enumerate(edges[::5]):
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        net.append(
            f'<circle r="2.2" fill="{G2}"><animateMotion dur="{3 + k % 4}s" repeatCount="indefinite" '
            f'begin="{k * 0.6:.1f}s" path="M{x1},{y1} L{x2},{y2}"/></circle>')

    term_lines = [
        ("$ whoami", "cmd"),
        ("solution-architect · tech-lead", "out"),
        ("$ cat focus.txt", "cmd"),
        ("multi-tenant SaaS · distributed systems", "out"),
        ("legacy modernisation · HIPAA-aligned", "out"),
        ("$ uptime", "cmd"),
        ("8+ years · 10 roles · still shipping", "out"),
    ]
    tx, ty, tw, th = 556, 34, 410, 236
    term = [
        f'<g transform="translate({tx},{ty})">',
        f'<rect width="{tw}" height="{th}" rx="12" fill="{t["term"]}" stroke="{t["border"]}"/>',
        f'<rect width="{tw}" height="30" rx="12" fill="#161b22"/><rect y="18" width="{tw}" height="12" fill="#161b22"/>',
        '<circle cx="20" cy="15" r="5.5" fill="#ff5f57"/><circle cx="38" cy="15" r="5.5" fill="#febc2e"/>'
        '<circle cx="56" cy="15" r="5.5" fill="#28c840"/>',
        f'<text x="{tw / 2}" y="19.5" text-anchor="middle" class="ttitle">rashintha@github: ~</text>',
    ]
    t0 = 0.4
    for n, (line, kind) in enumerate(term_lines):
        y = 56 + n * 23
        w = len(line) * 8.4 + 24
        dur = 0.05 * len(line) if kind == "cmd" else 0.25
        term.append(
            f'<clipPath id="c{n}"><rect x="16" y="{y - 15}" height="21" width="0">'
            f'<animate attributeName="width" from="0" to="{w:.0f}" begin="{t0:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
            f'</rect></clipPath>')
        cls = "tcmd" if kind == "cmd" else "tout"
        term.append(f'<text x="18" y="{y}" class="{cls}" clip-path="url(#c{n})">{esc(line)}</text>')
        t0 += dur + (0.35 if kind == "cmd" else 0.15)
    last_y = 56 + len(term_lines) * 23
    term.append(f'<text x="18" y="{last_y}" class="tcmd">$ <tspan class="cursor">▋</tspan></text>')
    term.append("</g>")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{G1}"/><stop offset=".55" stop-color="{G2}"/><stop offset="1" stop-color="{G3}"/>
  </linearGradient>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["bg2"]}"/><stop offset="1" stop-color="{t["bg"]}"/>
  </linearGradient>
  <radialGradient id="glow" cx=".18" cy=".3" r=".6">
    <stop offset="0" stop-color="{G1}" stop-opacity=".22"/><stop offset="1" stop-color="{G1}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
  .edge {{ stroke: {t["muted"]}; stroke-opacity: .16; stroke-width: 1; }}
  .node {{ fill: {G2}; opacity: .35; animation: pulse 3.6s ease-in-out infinite; }}
  @keyframes pulse {{ 0%,100% {{ opacity: .2; }} 50% {{ opacity: .85; }} }}
  .hi {{ font: 500 20px {FONT}; fill: {t["muted"]}; }}
  .name {{ font: 800 46px {FONT}; fill: url(#g); }}
  .role {{ font: 600 21px {FONT}; fill: {t["text"]}; }}
  .tags {{ font: 400 15px {FONT}; fill: {t["muted"]}; }}
  .loc {{ font: 500 14px {FONT}; fill: {t["muted"]}; }}
  .ttitle {{ font: 500 12px {MONO}; fill: #8b949e; }}
  .tcmd {{ font: 600 13.5px {MONO}; fill: {G3}; }}
  .tout {{ font: 400 13.5px {MONO}; fill: #c9d1d9; }}
  .cursor {{ animation: blink 1s steps(1) infinite; fill: {G2}; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .fade {{ animation: up .8s ease-out backwards; }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  {"".join(net)}
  <rect width="{W}" height="4" fill="url(#g)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{t["border"]}"/>
<g class="fade" style="animation-delay:.1s"><text x="46" y="92" class="hi">Hi there, I'm</text></g>
<g class="fade" style="animation-delay:.25s"><text x="44" y="146" class="name">Rashintha Maduneth</text></g>
<g class="fade" style="animation-delay:.4s"><text x="46" y="184" class="role">Solution Architect · Technical Lead</text></g>
<g class="fade" style="animation-delay:.55s"><text x="46" y="214" class="tags">I turn business goals into clear, scalable technology.</text></g>
<g class="fade" style="animation-delay:.7s">
  <circle cx="52" cy="251" r="5" fill="{G3}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>
  <text x="66" y="256" class="loc">Colombo, Sri Lanka · open to remote &amp; relocation</text>
</g>
{"".join(term)}
</svg>'''


# --------------------------------------------------------------------------- #
# Experience timeline
# --------------------------------------------------------------------------- #
EXPERIENCE = [
    dict(logo="yuga.png", role="Development, Integration & Data Exchange Specialist", org="YUGA",
         where="Colombo · Remote", when="Aug 2026 – Present", years="NOW", kind="now",
         tags=["Part-time"], text="Systems integration and data exchange between platforms."),
    dict(logo="upwork.png", role="Solution Architect", org="Upwork · USA client",
         where="Remote", when="Apr 2024 – Jun 2026", years="'24–'26", kind="full",
         tags=["Full-time", "Freelance"],
         text="Architected a multi-tenant insurance SaaS from scratch: Go + Angular microservices on GCP "
              "Kubernetes, 100% automated tenant onboarding, NACHA ACH and commission engines."),
    dict(logo="creative-software.png", role="Solutions Architect (Consultant)", org="Creative Software Group",
         where="Colombo · Hybrid", when="Nov 2024 – May 2026", years="'24–'26", kind="part",
         tags=["Part-time", "On-demand"],
         text="Architecture for government, customs and healthcare platforms (CDNS, eChannelling); "
              "led the Software Engineering vertical of ~20 engineers."),
    dict(logo="maxim.png", role="Technical Lead & Solution Architect (Consultant)", org="Maxim Impressions",
         where="Colombo", when="Jan 2023 – Dec 2025", years="'23–'25", kind="part",
         tags=["Part-time", "On-demand"],
         text="High-availability Huawei Cloud design with MySQL InnoDB Cluster, CI/CD pipelines and an "
              "RFID conveyor tunnel control system."),
    dict(logo="paymedia.png", role="Business Consultant (Fintech Solution Architecture)", org="PayMedia",
         where="Colombo", when="Jun 2024 – Sep 2024", years="2024", kind="part",
         tags=["Part-time"],
         text="Microservices transformation of the DirectRemit, eKYC and Wallet platforms on Kubernetes."),
    dict(logo="creative-software.png", role="Technical Lead", org="Creative Software Group",
         where="Colombo", when="Jan 2023 – Apr 2024", years="'23–'24", kind="full",
         tags=["Full-time"],
         text="Led the Sri Lankan team of a Sweden · Norway · Sri Lanka group building a "
              "Measurement-as-a-Service platform on Azure."),
    dict(logo="champsoft.png", role="Tech Lead", org="ChampSoft",
         where="Colombo", when="Jan 2022 – Jan 2023", years="'22–'23", kind="full",
         tags=["Full-time", "★ Cheers Award 2022"],
         text="Led Sri Lankan and Indian teams on US insurance SaaS: vendor-agnostic APIs, NACHA payments "
              "and a HIPAA-oriented hosting migration."),
    dict(logo="egravity.png", role="Assistant Design Engineer", org="E Gravity Solutions",
         where="Sri Lanka", when="Feb 2019 – Jan 2022", years="'19–'22", kind="full",
         tags=["Full-time"],
         text="IoT firmware with two generations of over-the-air updates, telemetry dashboards, Modbus "
              "integrations and a thermal-screening kiosk."),
    dict(logo=None, role="B.Sc. (Electronics and IT)", org="University of Colombo",
         where="Faculty of Science", when="2015 – 2019", years="'15–'19", kind="study",
         tags=["Full-time study"], text="Electronics and information technology."),
    dict(logo="whileart.png", role="Software Engineer", org="WhileArt Technologies",
         where="Sri Lanka", when="Jan 2014 – Jan 2015", years="'14–'15", kind="full",
         tags=["Full-time"],
         text="Full-stack web apps, responsive websites and point-of-sale systems; ran the servers and network."),
]


def pill(x, y, label, color, t, solid=False):
    w = len(label) * 6.6 + 18
    if solid:
        body = f'<rect x="{x}" y="{y}" width="{w:.0f}" height="20" rx="10" fill="{color}"/>'
        fg = "#ffffff"
    else:
        body = (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="20" rx="10" fill="{color}" fill-opacity=".14" '
                f'stroke="{color}" stroke-opacity=".55"/>')
        fg = color
    return body + f'<text x="{x + w / 2:.1f}" y="{y + 14}" text-anchor="middle" class="pill" fill="{fg}">{esc(label)}</text>', w


def timeline(theme):
    t = THEMES[theme]
    W, CX, CW, GAP = 1000, 500, 418, 48
    STEP, TOP = 112, 70
    parts, cards = [], []
    y = TOP
    heights = []
    for i, e in enumerate(EXPERIENCE):
        left = i % 2 == 0
        x = CX - GAP - CW if left else CX + GAP
        color = KIND[e["kind"]]
        pad = 18
        role_lines = wrap(e["role"], 16.5, CW - 2 * pad, 0.56)
        text_lines = wrap(e["text"], 13, CW - 2 * pad, 0.52)
        h = pad + 48 + 16 + 21 * len(role_lines) + 20 + 18 * len(text_lines) + pad - 4
        heights.append((y, h))
        g = [f'<g class="card" style="animation-delay:{0.15 + i * 0.12:.2f}s">']
        g.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>')
        g.append(f'<rect x="{x}" y="{y + 14}" width="4" height="{h - 28}" rx="2" fill="{color}"/>')
        # logo tile
        lx, ly = x + pad, y + pad
        if e["logo"]:
            g.append(f'<image x="{lx}" y="{ly}" width="120" height="48" href="{logo_uri(e["logo"])}"/>')
            g.append(f'<rect x="{lx}" y="{ly}" width="120" height="48" rx="7" fill="none" stroke="{t["border"]}"/>')
        else:
            g.append(f'<rect x="{lx}" y="{ly}" width="120" height="48" rx="7" fill="url(#study)"/>')
            g.append(f'<path transform="translate({lx + 12},{ly + 12})" d="M14 0 L28 7 L14 14 L0 7 Z M6 10 v7 q8 5 16 0 v-7 l-8 4 z" fill="#fff"/>')
            g.append(f'<text x="{lx + 50}" y="{ly + 21}" class="uoc">UNIVERSITY</text>')
            g.append(f'<text x="{lx + 50}" y="{ly + 35}" class="uoc">OF COLOMBO</text>')
        # tags + dates to the right of the logo
        px = lx + 134
        for k, tag in enumerate(e["tags"]):
            solid = k == 0
            c = color if solid else ("#eab308" if tag.startswith("★") else t["muted"])
            svg, w = pill(px, ly + 1, tag, c, t, solid=solid)
            g.append(svg)
            px += w + 6
        g.append(f'<text x="{lx + 134}" y="{ly + 42}" class="when">{esc(e["when"])}</text>')
        # role, org, text
        ty = ly + 48 + 26
        for line in role_lines:
            g.append(f'<text x="{lx}" y="{ty}" class="role">{esc(line)}</text>')
            ty += 21
        g.append(f'<text x="{lx}" y="{ty}" class="org"><tspan fill="{color}" font-weight="700">{esc(e["org"])}</tspan>'
                 f'<tspan class="dim">  ·  {esc(e["where"])}</tspan></text>')
        ty += 22
        for line in text_lines:
            g.append(f'<text x="{lx}" y="{ty}" class="txt">{esc(line)}</text>')
            ty += 18
        # connector + year badge on the spine
        cy = y + 34
        ex = x + CW if left else x
        g.append(f'<line x1="{ex}" y1="{cy}" x2="{CX}" y2="{cy}" stroke="{color}" stroke-width="2" stroke-dasharray="3 4"/>')
        bw = 64
        g.append(f'<rect x="{CX - bw / 2}" y="{cy - 13}" width="{bw}" height="26" rx="13" fill="{t["bg"]}" stroke="{color}" stroke-width="2"/>')
        g.append(f'<text x="{CX}" y="{cy + 4.5}" text-anchor="middle" class="yr" fill="{color}">{esc(e["years"])}</text>')
        if e["kind"] == "now":
            g.append(f'<rect x="{CX - bw / 2}" y="{cy - 13}" width="{bw}" height="26" rx="13" fill="none" stroke="{color}" stroke-width="2">'
                     f'<animate attributeName="stroke-opacity" values="1;0;1" dur="1.8s" repeatCount="indefinite"/></rect>')
        g.append("</g>")
        cards.append("".join(g))
        y += STEP
    bottom = max(yy + hh for yy, hh in heights) + 40
    H = bottom + 10

    legend = []
    lx = 0
    items = [("Now", KIND["now"]), ("Full-time", KIND["full"]), ("Part-time / consulting", KIND["part"]), ("Study", KIND["study"])]
    total = sum(len(n) * 7.2 + 40 for n, _ in items)
    lx = CX - total / 2
    for name, c in items:
        legend.append(f'<circle cx="{lx + 7}" cy="26" r="6" fill="{c}"/><text x="{lx + 19}" y="31" class="legend">{esc(name)}</text>')
        lx += len(name) * 7.2 + 40

    spine = (f'<line x1="{CX}" y1="{TOP - 6}" x2="{CX}" y2="{bottom - 14}" stroke="url(#spine)" stroke-width="3" stroke-linecap="round"/>'
             f'<circle r="4" fill="{G2}"><animateMotion dur="6s" repeatCount="indefinite" path="M{CX},{bottom - 14} L{CX},{TOP - 6}"/></circle>'
             f'<circle cx="{CX}" cy="{bottom - 10}" r="7" fill="{t["bg"]}" stroke="{G1}" stroke-width="3"/>'
             f'<text x="{CX + 16}" y="{bottom - 5}" class="legend">where it started</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="spine" gradientUnits="userSpaceOnUse" x1="0" y1="{TOP}" x2="0" y2="{bottom}">
    <stop offset="0" stop-color="{KIND["now"]}"/><stop offset=".35" stop-color="{G2}"/><stop offset="1" stop-color="{G1}"/>
  </linearGradient>
  <linearGradient id="study" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#a855f7"/>
  </linearGradient>
</defs>
<style>
  .card {{ animation: in .7s ease-out backwards; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
  .role {{ font: 700 16.5px {FONT}; fill: {t["text"]}; }}
  .org {{ font: 500 13.5px {FONT}; }}
  .dim {{ fill: {t["muted"]}; font-weight: 400; }}
  .txt {{ font: 400 13px {FONT}; fill: {t["muted"]}; }}
  .when {{ font: 600 12.5px {FONT}; fill: {t["text"]}; }}
  .pill {{ font: 700 11px {FONT}; }}
  .yr {{ font: 800 12.5px {FONT}; }}
  .legend {{ font: 500 13px {FONT}; fill: {t["muted"]}; }}
  .uoc {{ font: 800 8.5px {FONT}; fill: #ffffff; letter-spacing: .6px; }}
</style>
{"".join(legend)}
{spine}
{"".join(cards)}
</svg>'''


# --------------------------------------------------------------------------- #
# Project cards
# --------------------------------------------------------------------------- #
PROJECTS = {
    "nodex": dict(owner="SudoCod", name="nodex", lang="Go", lcolor="#00ADD8", license="Apache-2.0",
                  desc="Learns every network you connect to and shows its devices as a live 3D world. "
                       "Cross-platform Go agent with a Three.js dashboard.",
                  chips=["Go", "Three.js", "SQLite", "mDNS · UPnP · ARP"], status="building now"),
    "open-insurance": dict(owner="SudoCod", name="open-insurance", lang="Go", lcolor="#00ADD8", license="Apache-2.0",
                           desc="Open-source corporate insurance platform: Go microservices behind Kong with Temporal "
                                "workflows and Kafka, plus Flutter, Android and iOS clients.",
                           chips=["Go", "PostgreSQL", "Kafka", "Temporal", "Flutter"], status="2026"),
    "nacha": dict(owner="rashintha", name="nacha", lang="Go", lcolor="#00ADD8", license="Apache-2.0",
                  desc="Go library for NACHA ACH files: batch, entry and addenda records with validation and "
                       "automatic control totals. Runs in production billing.",
                  chips=["Go", "Fintech", "ACH"], status=None),
    "logger": dict(owner="rashintha", name="logger", lang="Go", lcolor="#00ADD8", license="Apache-2.0",
                   desc="Lightweight Go logging library for APIs and services that writes to the terminal and a "
                        "log file at once.",
                   chips=["Go", "Logging"], status=None),
    "sftp-user-creator": dict(owner="rashintha", name="SFTP-User-Creator", lang="Go", lcolor="#00ADD8",
                              license="Apache-2.0",
                              desc="Reads an Excel sheet and provisions 2FA-enabled SFTP users with Google "
                                   "Authenticator. Includes an Ubuntu hardening guide.",
                              chips=["Go", "Security", "2FA"], status=None),
    "markdown-badges": dict(owner="rashintha", name="markdown-badges", lang="Markdown", lcolor="#8b949e",
                            license="GPL-3.0",
                            desc="A ready-to-copy collection of shields.io badges for READMEs and docs — "
                                 "replace the text and paste.",
                            chips=["Markdown", "shields.io"], status=None),
}


def card(key, theme):
    p, t = PROJECTS[key], THEMES[theme]
    W, H = 480, 190
    lines = wrap(p["desc"], 13.5, W - 48, 0.49)[:3]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{G1}"/>
<stop offset=".55" stop-color="{G2}"/><stop offset="1" stop-color="{G3}"/></linearGradient></defs>
<style>
  .owner {{ font: 400 15px {FONT}; fill: {t["muted"]}; }}
  .name {{ font: 700 17px {FONT}; fill: {t["text"]}; }}
  .desc {{ font: 400 13.5px {FONT}; fill: {t["muted"]}; }}
  .meta {{ font: 500 12px {FONT}; fill: {t["muted"]}; }}
  .chip {{ font: 600 11px {FONT}; fill: {t["text"]}; }}
  .status {{ font: 700 11px {FONT}; fill: #ffffff; }}
</style>''',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>',
           f'<clipPath id="r"><rect width="{W}" height="{H}" rx="14"/></clipPath><rect width="{W}" height="4" fill="url(#g)" clip-path="url(#r)"/>',
           # repo icon
           f'<g transform="translate(24,24)" fill="{t["muted"]}"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/></g>',
           f'<text x="48" y="38"><tspan class="owner">{esc(p["owner"])} / </tspan><tspan class="name">{esc(p["name"])}</tspan></text>']
    if p["status"]:
        sw = len(p["status"]) * 6.6 + 30
        out.append(f'<rect x="{W - 24 - sw:.0f}" y="21" width="{sw:.0f}" height="22" rx="11" fill="{G3}"/>'
                   f'<circle cx="{W - 24 - sw + 12:.0f}" cy="32" r="3.5" fill="#fff"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                   f'<text x="{W - 24 - sw + 21:.0f}" y="36" class="status">{esc(p["status"])}</text>')
    y = 70
    for line in lines:
        out.append(f'<text x="24" y="{y}" class="desc">{esc(line)}</text>')
        y += 20
    x = 24
    for c in p["chips"]:
        w = len(c) * 6.5 + 18
        out.append(f'<rect x="{x}" y="128" width="{w:.0f}" height="22" rx="11" fill="{G2}" fill-opacity=".12" stroke="{G2}" stroke-opacity=".45"/>'
                   f'<text x="{x + w / 2:.1f}" y="143" text-anchor="middle" class="chip">{esc(c)}</text>')
        x += w + 6
    out.append(f'<circle cx="30" cy="170" r="6" fill="{p["lcolor"]}"/><text x="42" y="174" class="meta">{esc(p["lang"])}</text>')
    lic_x = 42 + len(p["lang"]) * 7 + 22
    out.append(f'<g transform="translate({lic_x},162)" fill="{t["muted"]}"><path d="M8.75.75V2h.985c.304 0 .603.08.867.231l1.29.736c.038.022.08.033.124.033h2.234a.75.75 0 0 1 0 1.5h-.427l2.111 4.692a.75.75 0 0 1-.154.838l-.53-.53.529.531-.001.002-.002.002-.006.006-.006.005-.01.01-.045.04c-.21.176-.441.327-.686.45C14.556 10.78 13.88 11 13 11a4.498 4.498 0 0 1-2.023-.454 3.544 3.544 0 0 1-.686-.45l-.045-.04-.016-.015-.006-.006-.004-.004v-.001a.75.75 0 0 1-.154-.838L12.178 4.5h-.162c-.305 0-.604-.079-.868-.231l-1.29-.736a.245.245 0 0 0-.124-.033H8.75V13h2.5a.75.75 0 0 1 0 1.5h-6.5a.75.75 0 0 1 0-1.5h2.5V3.5h-.984a.245.245 0 0 0-.124.033l-1.289.737c-.265.15-.564.23-.869.23h-.162l2.112 4.692a.75.75 0 0 1-.154.838l-.53-.53.529.531-.001.002-.002.002-.006.006-.016.015-.045.04c-.21.176-.441.327-.686.45C4.556 10.78 3.88 11 3 11a4.498 4.498 0 0 1-2.023-.454 3.544 3.544 0 0 1-.686-.45l-.045-.04-.016-.015-.006-.006-.004-.004v-.001a.75.75 0 0 1-.154-.838L2.178 4.5H1.75a.75.75 0 0 1 0-1.5h2.234a.249.249 0 0 0 .125-.033l1.288-.737c.265-.15.564-.23.869-.23h.984V.75a.75.75 0 0 1 1.5 0Zm2.945 8.477c.285.135.718.273 1.305.273s1.02-.138 1.305-.273L13 6.327Zm-10 0c.285.135.718.273 1.305.273s1.02-.138 1.305-.273L3 6.327Z"/></g>'
               f'<text x="{lic_x + 22}" y="174" class="meta">{esc(p["license"])}</text>')
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------- #
# Footer wave
# --------------------------------------------------------------------------- #
def footer(theme):
    t = THEMES[theme]
    W, H = 1000, 120
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{G1}"/>
<stop offset=".55" stop-color="{G2}"/><stop offset="1" stop-color="{G3}"/></linearGradient></defs>
<style>.t {{ font: 600 16px {FONT}; fill: {t["text"]}; }}</style>
<path fill="url(#g)" opacity=".18">
  <animate attributeName="d" dur="8s" repeatCount="indefinite" values="
  M0 70 C 200 40, 350 100, 500 70 S 800 40, 1000 70 V120 H0 Z;
  M0 70 C 200 100, 350 40, 500 70 S 800 100, 1000 70 V120 H0 Z;
  M0 70 C 200 40, 350 100, 500 70 S 800 40, 1000 70 V120 H0 Z"/>
</path>
<path fill="url(#g)" opacity=".35">
  <animate attributeName="d" dur="6s" repeatCount="indefinite" values="
  M0 90 C 250 70, 400 110, 600 88 S 850 70, 1000 92 V120 H0 Z;
  M0 90 C 250 110, 400 70, 600 92 S 850 110, 1000 88 V120 H0 Z;
  M0 90 C 250 70, 400 110, 600 88 S 850 70, 1000 92 V120 H0 Z"/>
</path>
<text x="{W / 2}" y="40" text-anchor="middle" class="t">Thanks for stopping by — let's build something that scales.</text>
</svg>'''


def main():
    for theme in THEMES:
        write(f"banner-{theme}.svg", banner(theme))
        write(f"timeline-{theme}.svg", timeline(theme))
        write(f"footer-{theme}.svg", footer(theme))
        for key in PROJECTS:
            write(f"card-{key}-{theme}.svg", card(key, theme))
    print("assets written to", ASSETS)


if __name__ == "__main__":
    main()
