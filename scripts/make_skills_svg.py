"""Genera skills.svg: panel de tecnologías con logos, agrupado por área.

Solo tecnologías que figuran en los CV o en los proyectos (nada aspiracional).
Los logos (assets/logos) van incrustados, porque GitHub no carga recursos externos
desde un SVG. Vienen de Devicon (MIT) y Simple Icons (CC0); las marcas son de sus dueños.
Con STATIC=1 genera un cuadro fijo. Solo biblioteca estándar.

Uso: python scripts/make_skills_svg.py
"""
from __future__ import annotations

import base64
import os
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "assets" / "logos"
OUT = ROOT / "skills.svg"
STATIC = os.environ.get("STATIC") == "1"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
LIGHT = "#e6edf3"

# (nombre visible, archivo, ajuste). El ajuste es un color para logos de un solo trazo
# (Simple Icons) o un par (viejo, nuevo) para aclarar tonos que se pierden en fondo oscuro.
GROUPS = [
    ("Data & BI", [
        ("Power BI", "powerbi", "#F2C811"), ("Excel", "microsoftexcel", "#33C481"),
        ("PostgreSQL", "postgresql", None), ("MySQL", "mysql", ("#00618A", "#4DB3DB")),
        ("SQLite", "sqlite", ("#003B57", "#7FC4E8")), ("Pandas", "pandas", ("#130754", LIGHT)),
        ("NumPy", "numpy", None), ("P. Automate", "powerautomate", "#3B8BFF"),
    ]),
    ("Code & ML", [
        ("Python", "python", None), ("Java", "java", None), ("C++", "cplusplus", None),
        ("Bash", "bash", "#4EAA25"), ("Jupyter", "jupyter", None),
        ("scikit-learn", "scikitlearn", ("#010101", LIGHT)), ("PyTorch", "pytorch", None),
    ]),
    ("Backend & Web", [
        ("FastAPI", "fastapi", None), ("Spring Boot", "spring", None),
        ("SQLAlchemy", "sqlalchemy", "#F0533A"), ("Pytest", "pytest", None),
        ("React", "react", None), ("Nginx", "nginx", "#00B14F"),
    ]),
    ("Cloud & DevOps", [
        ("AWS", "aws", ("#252f3e", LIGHT)), ("Azure", "azure", None), ("Docker", "docker", None),
        ("Terraform", "terraform", None), ("GH Actions", "githubactions", None),
        ("Ubuntu", "ubuntu", None), ("Git", "git", None),
    ]),
    ("Security", [
        ("Trivy", "trivy", "#4FA3FF"), ("Semgrep", None, "SG"),
        ("Wireshark", "wireshark", "#3FA9E0"), ("OWASP", "owasp", LIGHT),
    ]),
]
W, TOP, ROW, X0, STEP, TILE, ICON = 860, 64, 84, 146, 87, 52, 32


def data_uri(name: str, fix) -> str:
    svg = (LOGOS / f"{name}.svg").read_text(encoding="utf-8")
    if isinstance(fix, str):
        svg = svg.replace("<svg ", f'<svg fill="{fix}" ', 1)
    elif fix:
        old, new = fix
        for variant in {old, old.lower(), old.upper()}:
            svg = svg.replace(variant, new)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def main() -> None:
    parts, names, k = [], [], 0
    for r, (group, items) in enumerate(GROUPS):
        y = TOP + r * ROW
        parts.append(f'<text class="g" x="20" y="{y + TILE / 2 + 4}">{escape(group)}</text>')
        if r:
            parts.append(f'<line x1="20" y1="{y - 9}" x2="{W - 20}" y2="{y - 9}" stroke="#21262d"/>')
        for i, (label, name, fix) in enumerate(items):
            x = X0 + i * STEP
            cx = x + STEP / 2
            style = "" if STATIC else f' style="animation-delay:{0.2 + k * 0.045:.3f}s"'
            if name:
                icon = (f'<image x="{cx - ICON / 2}" y="{y + (TILE - ICON) / 2}" width="{ICON}" height="{ICON}" '
                        f'href="{data_uri(name, fix)}"/>')
            else:                                 # sin logo libre disponible: iniciales
                icon = f'<text class="i" x="{cx}" y="{y + TILE / 2 + 6}" text-anchor="middle">{fix}</text>'
            parts.append(
                f'<g class="t"{style}><rect x="{cx - TILE / 2}" y="{y}" width="{TILE}" height="{TILE}" rx="11" '
                f'fill="#161b22" stroke="#30363d"/>'
                f'{icon}'
                f'<text class="n" x="{cx}" y="{y + TILE + 14}" text-anchor="middle">{escape(label)}</text></g>'
            )
            names.append(label)
            k += 1
    h = TOP + len(GROUPS) * ROW + 6
    anim = "" if STATIC else """
    .t{transform-box:fill-box;transform-origin:center;animation:pop .4s ease-out both}
    @keyframes pop{from{opacity:0;transform:translateY(8px) scale(.8)}to{opacity:1;transform:none}}
    @media (prefers-reduced-motion:reduce){.t{animation:none}}"""
    OUT.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Tech stack: {escape(', '.join(names))}">
  <style>
    text{{font-family:{FONT}}}
    .ttl{{font-size:12px;fill:#c9d1d9}}
    .g{{font-size:12.5px;font-weight:700;fill:#a855f7}}
    .i{{font-size:17px;font-weight:700;fill:#2acfa6}}
    .n{{font-size:10.5px;fill:#adbac7}}{anim}
  </style>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>
  <circle cx="20" cy="18" r="5" fill="#ff5f56"/><circle cx="37" cy="18" r="5" fill="#ffbd2e"/><circle cx="54" cy="18" r="5" fill="#27c93f"/>
  <text class="ttl" x="{W / 2}" y="22" text-anchor="middle">italo@pucp: ~ $ ls ./skills</text>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="#30363d"/>
  {''.join(parts)}
</svg>
""", encoding="utf-8")
    print(f"escrito {OUT.name}: {len(names)} tecnologias, {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
