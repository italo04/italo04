"""Descarga el calendario público de contribuciones y lo guarda en data/contributions.json.

No usa token ni la API: lee el mismo fragmento HTML que muestra el perfil
(https://github.com/users/<usuario>/contributions). Solo biblioteca estándar.

Uso: python scripts/fetch_contributions.py [usuario]
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "italo04"
URL = f"https://github.com/users/{USER}/contributions"
OUT = Path(__file__).resolve().parent.parent / "data" / "contributions.json"


class CalendarParser(HTMLParser):
    """Junta las celdas de día (fecha, nivel) y los tooltips (cantidad)."""

    def __init__(self) -> None:
        super().__init__()
        self.cells: dict[str, dict] = {}      # id de celda -> {date, level}
        self.counts: dict[str, int] = {}      # id de celda -> contribuciones
        self._tip_for: str | None = None
        self._tip_text: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in (a.get("class") or "") and a.get("data-date"):
            self.cells[a["id"]] = {"date": a["data-date"], "level": int(a.get("data-level", 0))}
        elif tag == "tool-tip" and a.get("for"):
            self._tip_for, self._tip_text = a["for"], []

    def handle_data(self, data):
        if self._tip_for:
            self._tip_text.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self._tip_for:
            text = "".join(self._tip_text)
            m = re.match(r"\s*([\d,]+)\s+contribution", text)
            self.counts[self._tip_for] = int(m.group(1).replace(",", "")) if m else 0
            self._tip_for = None


def streaks(days: list[dict]) -> tuple[int, int]:
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    # La racha actual no se rompe por un día de hoy todavía en cero.
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["count"] > 0:
            current += 1
        elif i == 0:
            continue
        else:
            break
    return current, longest


def main() -> None:
    req = urllib.request.Request(URL, headers={"User-Agent": "profile-art-bot"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8")

    p = CalendarParser()
    p.feed(html)
    if not p.cells:
        sys.exit("No se encontraron celdas del calendario; ¿cambió el HTML de GitHub?")

    days = sorted(
        ({"date": c["date"], "level": c["level"], "count": p.counts.get(cid, 0)} for cid, c in p.cells.items()),
        key=lambda d: d["date"],
    )
    current, longest = streaks(days)
    best = max(days, key=lambda d: d["count"])
    data = {
        "user": USER,
        "generated": date.today().isoformat(),
        "total": sum(d["count"] for d in days),
        "active_days": sum(1 for d in days if d["count"] > 0),
        "current_streak": current,
        "longest_streak": longest,
        "best_day": {"date": best["date"], "count": best["count"]},
        "days": days,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"{len(days)} días · {data['total']} contribuciones · racha actual {current} · más larga {longest}")


if __name__ == "__main__":
    main()
