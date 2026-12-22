"""Genera info-card.svg: un panel estilo neofetch que se imprime línea por línea.

Solo datos confirmados (ver CONTEXTO_Y_EXPERIENCIA.md en el espacio de prácticas).
Con STATIC=1 genera un cuadro fijo, útil para previsualizar.

Uso: python scripts/make_info_card.py
"""
from __future__ import annotations

import os
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "info-card.svg"
STATIC = os.environ.get("STATIC") == "1"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
W, H = 490, 414
LINE = 20.5

# (clave, valor). Clave None = línea de continuación; clave "" = separador.
ROWS: list[tuple[str | None, str]] = [
    ("Study", "Computer Engineering @ PUCP · 9th term"),
    ("Seeking", "Pre-professional internship · 30 h/week"),
    ("Focus", "Data & BI · Backend · Cloud / DevSecOps"),
    ("Thesis", "Offline IoT payments on Azure"),
    (None, "IoT Hub · Functions · Cosmos DB · MQTT/TLS"),
    ("Stack", "Python · FastAPI · PostgreSQL · SQL · Docker"),
    (None, "Power BI · PyTorch · React · GitHub Actions"),
    ("Prev", "Lifeguard @ Kalahari Resorts (Work & Travel)"),
    ("Langs", "Spanish (native) · English (C1)"),
    ("", ""),
    ("Highlights", ""),
    (None, "▸ DevSecOps CI: 7 security gates, 97% coverage"),
    (None, "▸ Co-author, DINOv2 + LoRA poster @ WAIMLAp 2026"),
    (None, "▸ Fintech API: 20 concurrent transfers, 0 imbalances"),
    (None, "▸ PaqRap (team of 4): React map + Docker/AWS"),
    ("Community", "IEEE PUCP · DSC PUCP · EQUIPU"),
]
BLOCKS = ["#1e1b4b", "#ff5f56", "#27c93f", "#ffbd2e", "#6366f1", "#a855f7", "#00f2fe", "#c9d1d9"]


def main() -> None:
    lines = []
    y = 74
    key_x, val_x = 20, 118
    for i, (key, val) in enumerate(ROWS):
        delay = 0.35 + i * 0.11
        style = "" if STATIC else f' style="animation-delay:{delay:.2f}s"'
        if key == "":
            y += LINE * 0.45
            continue
        parts = []
        if key:
            parts.append(f'<tspan class="k" x="{key_x}">{escape(key)}</tspan>')
            if val:
                parts.append(f'<tspan class="sep">:</tspan>')
        if val:
            cls = "v hl" if val.startswith("▸") else "v"
            parts.append(f'<tspan class="{cls}" x="{val_x}">{escape(val)}</tspan>')
        lines.append(f'<text class="ln" y="{y:.1f}"{style}>{"".join(parts)}</text>')
        y += LINE

    n = len(ROWS)
    blocks_delay = 0.35 + n * 0.11
    bstyle = "" if STATIC else f' style="animation-delay:{blocks_delay:.2f}s"'
    blocks = "".join(
        f'<rect x="{key_x + k * 26}" y="{y - 4:.1f}" width="22" height="12" rx="2" fill="{c}"/>' for k, c in enumerate(BLOCKS)
    )

    anim = "" if STATIC else """
    .ln,.blk{animation:type .38s ease-out both}
    @keyframes type{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}
    @media (prefers-reduced-motion:reduce){.ln,.blk{animation:none}}"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Italo Ramos: Computer Engineering student at PUCP, 9th term, seeking a pre-professional internship in data, backend and cloud">
  <style>
    text{{font-family:{FONT};font-size:12px}}
    .k{{fill:#a855f7;font-weight:700}}
    .sep{{fill:#7d8590}}
    .v{{fill:#c9d1d9}}
    .hl{{fill:#e6edf3}}
    .ttl{{fill:#c9d1d9}}
    .user{{fill:#00f2fe;font-weight:700;font-size:13px}}
    .at{{fill:#c9d1d9;font-size:13px}}
    .host{{fill:#a855f7;font-weight:700;font-size:13px}}
    .rule{{fill:#30363d}}{anim}
  </style>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>
  <circle cx="20" cy="18" r="5" fill="#ff5f56"/><circle cx="37" cy="18" r="5" fill="#ffbd2e"/><circle cx="54" cy="18" r="5" fill="#27c93f"/>
  <text class="ttl" x="{W / 2}" y="22" text-anchor="middle">italo@pucp: ~ $ neofetch</text>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="#30363d"/>
  <text x="{key_x}" y="56"><tspan class="user">italo</tspan><tspan class="at">@</tspan><tspan class="host">pucp</tspan><tspan class="rule" x="{key_x + 100}">────────────────────────────────────</tspan></text>
  {''.join(lines)}
  <g class="blk"{bstyle}>{blocks}</g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"escrito {OUT.name} (alto usado {y:.0f}/{H})")


if __name__ == "__main__":
    main()
