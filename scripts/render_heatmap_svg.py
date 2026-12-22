"""Dibuja data/contributions.json como un heatmap SVG animado (contrib-heatmap.svg).

Las casillas aparecen una vez en diagonal y se quedan fijas (sin bucle).
La animación es CSS dentro del propio SVG, que GitHub sí reproduce en un <img>.
Con STATIC=1 genera un cuadro fijo, útil para previsualizar.

Uso: python scripts/render_heatmap_svg.py
"""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "contributions.json"
OUT = ROOT / "contrib-heatmap.svg"
STATIC = os.environ.get("STATIC") == "1"

# Rampa morada, a juego con el resto del perfil: vacío -> más intenso (5 = días récord).
PALETTE = ["#161b22", "#2e1065", "#5b21b6", "#7c3aed", "#a855f7", "#e9d5ff"]
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
W, H = 860, 232
CELL, STEP = 12, 15
X0, Y0 = 52, 78
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    days = data["days"]
    first = date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7          # domingo = fila 0, como en GitHub
    top = max(d["count"] for d in days)

    cells, months = [], []
    last_month, last_label_x = None, -999
    for i, d in enumerate(days):
        pos = i + offset
        col, row = divmod(pos, 7)
        level = 5 if top > 0 and d["count"] == top else d["level"]
        x, y = X0 + col * STEP, Y0 + row * STEP
        delay = (col + row) * 0.018
        style = "" if STATIC else f' style="animation-delay:{delay:.3f}s"'
        title = f"{d['count']} contribution{'s' if d['count'] != 1 else ''} on {d['date']}"
        cells.append(
            f'<rect class="c" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{PALETTE[level]}"{style}><title>{title}</title></rect>'
        )
        # Etiqueta de mes en la primera columna donde empieza; se omite si chocaría con la anterior.
        if row == 0 or i == 0:
            m = date.fromisoformat(d["date"]).month
            if m != last_month:
                if x - last_label_x >= 3 * STEP:
                    months.append(f'<text class="lbl" x="{x}" y="{Y0 - 8}">{MONTHS[m - 1]}</text>')
                    last_label_x = x
                last_month = m

    weekdays = "".join(
        f'<text class="lbl" x="{X0 - 8}" y="{Y0 + r * STEP + 10}" text-anchor="end">{n}</text>'
        for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )

    legend_x = W - 30 - 6 * STEP - 70
    legend = [f'<text class="lbl" x="{legend_x}" y="{H - 22}">Less</text>']
    for k, color in enumerate(PALETTE):
        legend.append(
            f'<rect x="{legend_x + 34 + k * STEP}" y="{H - 32}" width="{CELL}" height="{CELL}" rx="2.5" fill="{color}"/>'
        )
    legend.append(f'<text class="lbl" x="{legend_x + 34 + 6 * STEP + 4}" y="{H - 22}">More</text>')

    best = data["best_day"]
    stats = (
        f'<tspan class="hi">{data["total"]:,}</tspan> contributions in the last year'
        f'  ·  current streak <tspan class="hi">{data["current_streak"]}</tspan>'
        f'  ·  longest <tspan class="hi">{data["longest_streak"]}</tspan>'
        f'  ·  best day <tspan class="hi">{best["count"]}</tspan>'
    )

    anim = "" if STATIC else """
    .c{transform-box:fill-box;transform-origin:center;animation:pop .42s cubic-bezier(.2,.8,.3,1.2) both}
    @keyframes pop{from{opacity:0;transform:translateY(-7px) scale(.4)}to{opacity:1;transform:none}}
    .foot{animation:fade .6s ease-out 1.2s both}
    @keyframes fade{from{opacity:0}to{opacity:1}}
    .cur{animation:blink 1s steps(1) infinite}
    @keyframes blink{50%{opacity:0}}
    @media (prefers-reduced-motion:reduce){.c,.foot,.cur{animation:none}}"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(data['user'])} contribution graph: {data['total']} contributions in the last year">
  <style>
    text{{font-family:{FONT}}}
    .lbl{{font-size:10px;fill:#7d8590}}
    .ttl{{font-size:12px;fill:#c9d1d9}}
    .stat{{font-size:11.5px;fill:#8b949e}}
    .hi{{fill:#d8b4fe;font-weight:700}}
    .pr{{fill:#a855f7}}{anim}
  </style>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>
  <circle cx="20" cy="18" r="5" fill="#ff5f56"/><circle cx="37" cy="18" r="5" fill="#ffbd2e"/><circle cx="54" cy="18" r="5" fill="#27c93f"/>
  <text class="ttl" x="{W / 2}" y="22" text-anchor="middle">{escape(data['user'])}@github: ~/contributions</text>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="#30363d"/>
  <text class="ttl" x="20" y="56"><tspan class="pr">$</tspan> ./contributions.sh --last-year<tspan class="cur"> ▌</tspan></text>
  {''.join(months)}
  {weekdays}
  {''.join(cells)}
  <g class="foot">
    <text class="stat" x="{X0}" y="{H - 22}">{stats}</text>
    {''.join(legend)}
  </g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"escrito {OUT.name} ({len(days)} casillas)")


if __name__ == "__main__":
    main()
