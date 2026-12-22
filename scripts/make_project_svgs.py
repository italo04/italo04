"""Genera los diagramas de proyectos del README (assets/projects/*.svg).

Cada diagrama muestra un comportamiento comprobable del repositorio, no una captura:
  race.svg      test_race_condition_twenty_concurrent_debits (fintech-transaction-engine)
  pipeline.svg  tiempos reales de una corrida de devsecops-pipeline (30-nov-2026)
  detour.svg    ilustración de un desvío por bloqueo vial (paqrap)
  leak.svg      la fuga temporal documentada en el README del proyecto de churn

El estado sin animación siempre es el resultado final, así el diagrama se entiende igual
si el navegador no anima o el visitante pide menos movimiento. Solo biblioteca estándar.

Uso: python scripts/make_project_svgs.py
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "projects"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
BG, PANEL, LINE = "#0d1117", "#161b22", "#30363d"
TEXT, MUTED = "#e6edf3", "#9aa5b1"
VIOLET, CYAN, GREEN, RED = "#a855f7", "#22d3ee", "#3fb950", "#ff6b61"


def page(name: str, h: int, label: str, body: str, css: str = "", w: int = 860) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <style>
    text{{font-family:{SANS};font-size:14px;fill:{TEXT}}}
    .m{{fill:{MUTED};font-size:13px}}
    .c{{font-family:{MONO};font-size:13px}}
    .b{{font-weight:600}}
    {css}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{LINE}"/>
  {body}
</svg>
""", encoding="utf-8")
    print("escrito", name)


def race() -> None:
    n, winner, cycle = 20, 6, 11.0
    gate_x, mid = 372, 168
    css, dots, ghosts = [], [], []
    order = [winner] + [i for i in range(n) if i != winner]
    for place, i in enumerate(order):
        sx, sy = 44 + (i % 4) * 26, 104 + (i // 4) * 32          # salida: 4 x 5
        qx, qy = gate_x - 26 - place * 15, mid                     # cola frente a la billetera
        if place == 0:
            fx, fy, color = 706, 97, GREEN
        else:
            k = place - 1
            fx, fy, color = 604 + (k % 10) * 21, 216 + (k // 10) * 21, RED
        t = 24 + place * 1.9
        css.append(
            f"@keyframes d{i}{{0%,5%{{transform:translate({sx - fx}px,{sy - fy}px);fill:{CYAN}}}"
            f"15%,{t:.1f}%{{transform:translate({qx - fx}px,{qy - fy}px);fill:{CYAN}}}"
            f"{t + 1:.1f}%{{fill:{color}}}"
            f"{t + 5:.1f}%,100%{{transform:none;fill:{color}}}}}"
            f".d{i}{{animation:d{i} {cycle}s cubic-bezier(.5,0,.2,1) infinite}}"
        )
        ghosts.append(f'<circle cx="{sx}" cy="{sy}" r="6.5" fill="none" stroke="#3d4652"/>')
        dots.append(f'<circle class="d{i}" cx="{fx}" cy="{fy}" r="6.5" fill="{color}"/>')
    css.append(
        f"@keyframes full{{0%,25%{{opacity:1}}27%,100%{{opacity:0}}}}@keyframes empty{{0%,25%{{opacity:0}}27%,100%{{opacity:1}}}}"
        f"@keyframes all{{0%{{opacity:0}}3%,97%{{opacity:1}}100%{{opacity:0}}}}"
        f".full{{opacity:0;animation:full {cycle}s infinite}}.empty{{animation:empty {cycle}s infinite}}.all{{animation:all {cycle}s infinite}}"
        f"@media (prefers-reduced-motion:reduce){{circle,.full,.empty,.all{{animation:none!important}}}}"
    )
    body = f"""
  <text class="b" x="28" y="38">20 requests at once</text>
  <text class="m" x="28" y="58">each one asks for the full $100</text>
  <text class="b" x="{gate_x}" y="38">Wallet A</text>
  <text class="m" x="{gate_x}" y="58">one request at a time</text>
  <text class="b" x="590" y="38">Wallet B</text>
  <rect x="{gate_x}" y="84" width="150" height="168" rx="8" fill="{PANEL}" stroke="{VIOLET}" stroke-width="1.5"/>
  <text class="m" x="{gate_x + 75}" y="142" text-anchor="middle">balance</text>
  <g style="font-weight:600"><text class="full" x="{gate_x + 75}" y="178" text-anchor="middle" style="font-size:28px">$100</text>
  <text class="empty" x="{gate_x + 75}" y="178" text-anchor="middle" style="font-size:28px">$0</text></g>
  <text class="m" x="{gate_x + 75}" y="206" text-anchor="middle">never below zero</text>
  <path d="M{gate_x + 150} 124 L590 97" stroke="{LINE}" fill="none"/><path d="M{gate_x + 150} 212 L590 226" stroke="{LINE}" fill="none"/>
  <rect x="590" y="74" width="242" height="46" rx="8" fill="{PANEL}" stroke="{GREEN}"/>
  <text x="606" y="102" fill="{GREEN}" style="fill:{GREEN};font-weight:600">1 accepted</text>
  <text class="m" x="816" y="102" text-anchor="end">+$100</text>
  <text x="590" y="166" style="fill:{RED};font-weight:600">19 rejected</text>
  <text class="m" x="590" y="186">HTTP 422, nothing is charged</text>
  <rect x="590" y="200" width="242" height="54" rx="8" fill="{PANEL}" stroke="{LINE}"/>
  <g>{''.join(ghosts)}</g>
  <g class="all">{''.join(dots)}</g>"""
    page("race.svg", 280, "Twenty simultaneous requests try to withdraw the same 100 dollars from wallet A. "
         "One is accepted, nineteen are rejected with HTTP 422, and the balance ends at zero.", body, "\n    ".join(css))


def pipeline() -> None:
    # Segundos desde el inicio, tomados de la API de GitHub Actions (corrida del 30-nov-2026).
    gates = [("Secret scan", "Gitleaks", 1, 11), ("Static analysis", "Semgrep", 0, 24), ("Dockerfile lint", "Hadolint", 1, 8),
             ("Tests and coverage", "pytest", 1, 22), ("Kubernetes config", "Trivy", 2, 18),
             ("Container image", "Trivy", 27, 91), ("Bill of materials", "Syft", 94, 128)]
    x0, x1, y0, row = 250, 812, 82, 26
    sx = lambda s: x0 + (x1 - x0) * s / 130
    out = ['<text class="b" x="28" y="38">7 of 7 gates passed in 2 min 8 s</text>',
           '<text class="m" x="28" y="58">Run of Nov 30, 2026. The image is only built after the first five pass.</text>']
    for s in (0, 30, 60, 90, 120):
        out.append(f'<line x1="{sx(s):.1f}" y1="{y0 - 6}" x2="{sx(s):.1f}" y2="{y0 + 7 * row}" stroke="#21262d"/>'
                   f'<text class="m" x="{sx(s):.1f}" y="{y0 + 7 * row + 18}" text-anchor="middle">{s} s</text>')
    for i, (what, tool, a, b) in enumerate(gates):
        y = y0 + i * row
        color = CYAN if i < 5 else VIOLET
        out.append(f'<text x="28" y="{y + 13}" style="font-size:13.5px">{what}</text>'
                   f'<text class="m" x="236" y="{y + 13}" text-anchor="end">{tool}</text>'
                   f'<rect x="{sx(a):.1f}" y="{y}" width="{sx(b) - sx(a):.1f}" height="17" rx="4" fill="{color}"/>')
        out.append(f'<text class="m" x="{sx(b) + 8:.1f}" y="{y + 13}">{b - a} s</text>')
    page("pipeline.svg", 300, "Timeline of a real pipeline run: five checks run in parallel in the first 24 seconds, "
         "then the container image scan takes 64 seconds and the bill of materials 34 seconds.", "".join(out))


def detour() -> None:
    g, ox, oy, cols, rows = 26, 300, 26, 20, 8
    p = lambda c, r: (ox + c * g, oy + r * g)
    grid = "".join(f'<line x1="{ox}" y1="{oy + r * g}" x2="{ox + cols * g}" y2="{oy + r * g}"/>' for r in range(rows + 1))
    grid += "".join(f'<line x1="{ox + c * g}" y1="{oy}" x2="{ox + c * g}" y2="{oy + rows * g}"/>' for c in range(cols + 1))
    path = lambda pts: "M" + " L".join(f"{x} {y}" for x, y in (p(*q) for q in pts))
    old = path([(2, 6), (2, 3), (17, 3)])
    new = path([(2, 6), (2, 3), (7, 3), (7, 1), (12, 1), (12, 3), (17, 3)])
    (ax, ay), (bx, by) = p(2, 6), p(17, 3)
    (b0x, b0y), (b1x, _) = p(8, 3), p(11, 3)
    css = (f'.v{{offset-path:path("{new}");offset-rotate:auto;animation:go 9s cubic-bezier(.45,0,.55,1) infinite}}'
           "@keyframes go{0%,4%{offset-distance:0%}80%,100%{offset-distance:100%}}"
           "@media (prefers-reduced-motion:reduce){.v{animation:none;offset-distance:38%}}")
    body = f"""
  <text class="b" x="28" y="50">A street closes,</text><text class="b" x="28" y="70">the route goes around it</text>
  <text class="m" x="28" y="104">Closures are indexed by</text><text class="m" x="28" y="122">corner and by segment, so</text>
  <text class="m" x="28" y="140">checking one takes the same</text><text class="m" x="28" y="158">time however many there are.</text>
  <text class="m" x="28" y="224">Illustration of a 70 x 50 km grid</text>
  <g stroke="#21262d">{grid}</g>
  <path d="{old}" fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="3 6"/>
  <path d="M{b0x} {b0y} L{b1x} {b0y}" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>
  <text x="{(b0x + b1x) / 2}" y="{b0y + 22}" text-anchor="middle" style="fill:{RED};font-size:13px;font-weight:600">closed</text>
  <path d="{new}" fill="none" stroke="{CYAN}" stroke-width="3" stroke-linejoin="round"/>
  <rect x="{ax - 9}" y="{ay - 9}" width="18" height="18" rx="4" fill="{VIOLET}"/><text x="{ax + 18}" y="{ay + 5}" style="font-size:13px">warehouse</text>
  <circle cx="{bx}" cy="{by}" r="8" fill="{GREEN}"/><text x="{bx}" y="{by + 28}" text-anchor="middle" style="font-size:13px">customer</text>
  <g class="v"><rect x="-13" y="-7" width="26" height="14" rx="4" fill="{TEXT}"/><rect x="4" y="-5" width="6" height="10" rx="2" fill="{BG}"/></g>"""
    page("detour.svg", 260, "Illustration: a delivery route on a street grid avoids a closed segment and still reaches the customer.", body, css)


def leak() -> None:
    def row(y: int, title: str, sub: str, snap: int, color: str, bad: bool) -> str:
        close, x0, x1 = 560, 250, 820
        ticks = "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{TEXT}"/>' for x in (272, 304, 322, 366, 398, 442, 470))
        s = (f'<text class="b" x="28" y="{y - 4}">{title}</text><text class="m" x="28" y="{y + 15}">{sub}</text>'
             f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="2"/>{ticks}'
             f'<line x1="{close}" y1="{y - 13}" x2="{close}" y2="{y + 13}" stroke="{RED}" stroke-width="3"/>'
             f'<line x1="{snap}" y1="{y - 20}" x2="{snap}" y2="{y + 20}" stroke="{color}" stroke-width="2" stroke-dasharray="4 4"/>')
        if bad:
            s += (f'<text x="{snap}" y="{y - 28}" text-anchor="middle" style="fill:{color};font-size:13px">data cut</text>'
                  f'<path d="M470 {y + 22} H{snap}" stroke="{color}" stroke-width="2"/>'
                  f'<text x="{(470 + snap) / 2}" y="{y + 40}" text-anchor="middle" style="font-size:13px">"days inactive" already includes the closure</text>')
        else:
            s += (f'<text x="{snap}" y="{y - 28}" text-anchor="middle" style="fill:{color};font-size:13px">data cut</text>'
                  f'<path d="M{snap} {y + 22} H{x1}" stroke="{color}" stroke-width="2"/>'
                  f'<text x="{(snap + x1) / 2}" y="{y + 40}" text-anchor="middle" style="font-size:13px">predict what happens after the cut</text>')
        return s

    body = (f'<text class="b" x="28" y="38">ROC-AUC 0.998, and why I don\'t trust it</text>'
            f'<circle cx="566" cy="33" r="4" fill="{TEXT}"/><text class="m" x="578" y="38">transaction</text>'
            f'<line x1="680" y1="24" x2="680" y2="42" stroke="{RED}" stroke-width="3"/><text class="m" x="690" y="38">account closed</text>'
            + row(116, "What the model saw", "It learned the past", 770, VIOLET, True)
            + row(224, "What would be fair", "Cut first, then predict", 500, CYAN, False))
    page("leak.svg", 284, "Two timelines. In the first the data cut comes after the account was closed, so the days inactive feature leaks the answer. "
         "In the second the cut comes before the closure and the model has to predict it.", body)


if __name__ == "__main__":
    race()
    pipeline()
    detour()
    leak()
