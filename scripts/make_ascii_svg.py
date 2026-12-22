"""Convierte una foto en un retrato ASCII monocromo que se escribe fila por fila (avatar-ascii.svg).

Pasos:
  1. (Opcional) quita el fondo con rembg, si está instalado.
  2. Sube el contraste local con CLAHE (OpenCV) si está instalado; si no, ecualiza con Pillow.
  3. Pone el sujeto sobre blanco: el fondo cae en el carácter espacio y desaparece.
  4. Muestrea a una grilla de caracteres y elige cada glifo por brillo.

Se ejecuta solo en local, cuando cambias de foto (el workflow diario no lo usa):
  uv run --no-project --python 3.12 --with pillow --with opencv-python-headless \
      python scripts/make_ascii_svg.py foto.jpg
  (añade --with rembg para quitar el fondo automáticamente)

Opciones: --cols 100 (ancho en caracteres), --static (cuadro fijo para previsualizar),
--scene para una ilustración oscura con pantallas brillantes: ahí lo claro se dibuja denso
y las pantallas salen con el color de acento (--mask silueta.png resalta la figura).
"""
from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent.parent / "avatar-ascii.svg"
RAMP = " .`:-=+*cs#%@"          # claro (disperso) -> oscuro (denso); el espacio limpia el fondo
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
W, H = 370, 414                  # mismo alto que info-card.svg para que la fila quede pareja
HEADER = 44
CHAR_ASPECT = 0.5                # un carácter es ~el doble de alto que de ancho


def prep(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img).convert("RGBA")
    try:
        from rembg import remove  # type: ignore

        img = remove(img)
        print("fondo quitado con rembg")
    except ImportError:
        print("rembg no está instalado: se conserva el fondo (recorta la foto o usa un fondo claro)")
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    gray = Image.alpha_composite(white, img).convert("L")
    try:
        import cv2  # type: ignore
        import numpy as np

        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        arr = np.array(gray)
        mask = arr > 245                          # no realzar el fondo ya blanco
        out = clahe.apply(arr)
        out[mask] = 255
        gray = Image.fromarray(out)
        print("contraste local con CLAHE")
    except ImportError:
        gray = ImageOps.autocontrast(gray, cutoff=1)
        print("OpenCV no está instalado: autocontraste con Pillow")
    # Recorta al contenido (lo que no es blanco) con un pequeño margen.
    bbox = ImageOps.invert(gray).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bbox:
        pad = int(0.04 * max(gray.size))
        l, t, r, b = bbox
        gray = gray.crop((max(0, l - pad), max(0, t - pad), min(gray.width, r + pad), min(gray.height, b + pad)))
    return gray


def scene_rows(path: Path, cols: int, max_rows: int, mask_path: Path | None) -> tuple[list[str], list[str], int]:
    """Escena oscura: devuelve filas de glifos, filas de color ('g' = pantalla) y columnas.

    La máscara opcional marca la figura (255) y un objeto de apoyo (128, p. ej. la silla).
    Dentro de ella siempre hay una densidad mínima, para que la silueta se lea completa
    aunque sea más oscura que el fondo. Fuera, solo se dibujan pantallas y tonos cálidos.
    """
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    rows = max(1, round(cols * img.height / img.width * CHAR_ASPECT))
    if rows > max_rows:
        cols = max(1, round(max_rows * img.width / img.height / CHAR_ASPECT))
        rows = max_rows
    layer = Image.open(mask_path).convert("L") if mask_path else Image.new("L", img.size, 0)
    size = (cols, rows)
    px = img.resize(size, Image.LANCZOS).load()
    fig = layer.point(lambda v: 255 if v > 200 else 0).resize(size, Image.BOX).load()
    aux = layer.point(lambda v: 255 if 90 < v <= 200 else 0).resize(size, Image.BOX).load()
    edge = layer.point(lambda v: 255 if 30 < v <= 90 else 0).resize(size, Image.BOX).load()
    n = len(RAMP) - 1
    out, colors = [], []
    for y in range(rows):
        line, c = "", ""
        for x in range(cols):
            r, g, b = px[x, y]
            lum = 0.3 * r + 0.59 * g + 0.11 * b
            screen = False
            if edge[x, y] > 110 or 40 < fig[x, y] + aux[x, y] <= 127:
                tone = 0.0                       # contorno vacío que separa las formas
            elif fig[x, y] > 127:
                tone = 0.24 + 0.76 * min(1.0, lum / 82) ** 1.15
            elif aux[x, y] > 127:
                tone = 0.10 + 0.38 * min(1.0, lum / 60)
            elif g - r > 38 and g > 58:
                screen = True
                tone = 0.16 + 0.84 * min(1.0, max(0.0, (g - 72) / 80))
            else:
                tone = 0.8 * min(1.0, max(0.0, (r - 25) / 70)) ** 0.8
            line += RAMP[round(tone * n)]
            c += "g" if screen else "."
        out.append(line.rstrip())
        colors.append(c)
    return out, colors, cols


def color_runs(line: str, mask: str) -> str:
    """Agrupa caracteres seguidos del mismo color en un solo tspan."""
    parts, i = [], 0
    while i < len(line):
        j = i
        while j < len(line) and mask[j] == mask[i]:
            j += 1
        text = escape(line[i:j])
        parts.append(f'<tspan class="s">{text}</tspan>' if mask[i] == "g" else text)
        i = j
    return "".join(parts)


def to_rows(gray: Image.Image, cols: int, max_rows: int) -> tuple[list[str], int]:
    rows = max(1, round(cols * gray.height / gray.width * CHAR_ASPECT))
    if rows > max_rows:                          # foto muy vertical: limita filas y ajusta columnas
        cols = max(1, round(max_rows * gray.width / gray.height / CHAR_ASPECT))
        rows = max_rows
    small = gray.resize((cols, rows), Image.LANCZOS)
    px = small.load()
    n = len(RAMP) - 1
    out = []
    for y in range(rows):
        line = []
        for x in range(cols):
            v = px[x, y]
            line.append(" " if v >= 238 else RAMP[n - round(v / 255 * n)])
        out.append("".join(line).rstrip())
    while out and not out[-1].strip():
        out.pop()
    while out and not out[0].strip():
        out.pop(0)
    return out, cols


def render(rows: list[str], cols: int, used: int, static: bool, masks: list[str] | None = None) -> str:
    pad = 14
    cw = (W - 2 * pad) / cols                    # ancho de carácter que hace caber las columnas
    fs = cw / 0.6
    lh = cw / CHAR_ASPECT
    block_h = lh * len(rows)
    y0 = HEADER + (H - HEADER - block_h) / 2 + lh * 0.8
    texts = []
    for i, line in enumerate(rows):
        if not line.strip():
            continue
        delay = 0.25 + i * 0.045
        style = "" if static else f' style="animation-delay:{delay:.3f}s"'
        texts.append(
            f'<text class="r" x="{pad + (cols - used) * cw / 2:.2f}" y="{y0 + i * lh:.2f}" textLength="{cw * len(line):.2f}" '
            f'lengthAdjust="spacingAndGlyphs"{style}>{color_runs(line, masks[i]) if masks else escape(line)}</text>'
        )
    label = "ASCII art of a hooded developer at a desk with code on the screens" if masks else "ASCII portrait of Italo Ramos"
    anim = "" if static else """
    .r{animation:wipe .32s steps(14,end) both}
    @keyframes wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
    @media (prefers-reduced-motion:reduce){.r{animation:none}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" xml:space="preserve">
  <style>
    .r{{font-family:{FONT};font-size:{fs:.2f}px;fill:#c9d1d9;white-space:pre}}
    .s{{fill:#a855f7}}
    .ttl{{font-family:{FONT};font-size:12px;fill:#c9d1d9}}{anim}
  </style>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>
  <circle cx="20" cy="18" r="5" fill="#ff5f56"/><circle cx="37" cy="18" r="5" fill="#ffbd2e"/><circle cx="54" cy="18" r="5" fill="#27c93f"/>
  <text class="ttl" x="{W / 2 + 18}" y="22" text-anchor="middle">~ $ cat avatar.txt</text>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="#30363d"/>
  {''.join(texts)}
</svg>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("photo", type=Path)
    ap.add_argument("--cols", type=int, default=100)
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--scene", action="store_true")
    ap.add_argument("--mask", type=Path, help="con --scene: PNG con la figura en 255, el apoyo en 128 y contornos en 60")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    pad = 14
    cw = (W - 2 * pad) / a.cols
    max_rows = int((H - HEADER - 12) / (cw / CHAR_ASPECT))
    masks = None
    if a.scene:
        rows, masks, cols = scene_rows(a.photo, a.cols, max_rows, a.mask)
    else:
        rows, cols = to_rows(prep(a.photo), a.cols, max_rows)
    a.out.write_text(render(rows, a.cols, cols, a.static, masks), encoding="utf-8")
    print(f"escrito {a.out.name}: {len(rows)} filas × {cols} columnas")


if __name__ == "__main__":
    main()
