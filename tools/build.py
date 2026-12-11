#!/usr/bin/env python3
"""Rebuild the generated parts of the site from the files in data/.

Run from the repository root:

    uv run tools/build.py        # or: python3 tools/build.py

It rewrites the HTML between the `<!-- build:NAME -->` and
`<!-- /build:NAME -->` markers in index.html and work/index.html.
Standard library only; no dependencies.
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def replace_block(path: Path, name: str, html: str) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(<!-- build:{name} -->)(.*?)(\s*<!-- /build:{name} -->)", re.S
    )
    if not pattern.search(text):
        raise SystemExit(f"{path.name}: marker build:{name} not found")
    text = pattern.sub(lambda m: m.group(1) + "\n" + html + m.group(3), text, count=1)
    path.write_text(text, encoding="utf-8")


def play_icon() -> str:
    return (
        '<svg aria-hidden="true" width="80" height="80" viewBox="0 0 80 80">'
        '<circle cx="40" cy="40" r="34" fill="none" stroke="#c4291c" stroke-width="5"/>'
        '<path d="M33 26v28l22-14z" fill="#dadbd5"/></svg>'
    )


def rolls_html(photos, rolls, reels, prefix: str) -> str:
    out: list[str] = []
    for no, roll in enumerate(rolls, 1):
        items = [p for p in photos if p["category"] == roll["id"]]
        label = f"Roll {no}: {roll['name']}"
        out.append(f'<section class="roll" id="roll-{roll["id"]}" data-reveal="slide">')
        out.append('  <div class="roll-head">')
        out.append(f"    <h2>{escape(label)}</h2>")
        out.append(f'    <p>{len(items)} frames. {escape(roll["note"])}</p>')
        out.append("  </div>")
        out.append('  <div class="sheet-wrap">')
        out.append('    <div class="sprockets"></div>')
        out.append('    <div class="sheet">')
        for n, p in enumerate(items, 1):
            num = f"{n:02d}"
            out.append(
                f'      <a class="frame" href="{prefix}{p["file"]}" data-roll="{escape(label)}" data-n="{num}">'
                f'<img src="{prefix}{p["thumb"]}" alt="{escape(p["alt"])}" width="720" height="480" loading="lazy" decoding="async">'
                f'<span class="edge-no" aria-hidden="true">{num}</span></a>'
            )
        out.append("    </div>")
        out.append('    <div class="sprockets"></div>')
        out.append("  </div>")
        out.append("</section>")

    no = len(rolls) + 1
    out.append(f'<section class="roll" id="roll-reels" data-reveal="slide">')
    out.append('  <div class="roll-head">')
    out.append(f"    <h2>Roll {no}: Reels and videos</h2>")
    out.append(f"    <p>{len(reels)} films for hospitality and brand launches</p>")
    out.append("  </div>")
    out.append('  <div class="sheet-wrap">')
    out.append('    <div class="sprockets"></div>')
    out.append('    <div class="reels">')
    for n, r in enumerate(reels, 1):
        title = escape(r["title"])
        out.append(
            f'      <a class="reel" href="{escape(r["embed"])}" target="_blank" rel="noopener" '
            f'data-embed="{escape(r["embed"])}" data-title="{title}" aria-label="Play {title}">'
            f'<img src="{prefix}{r["poster"]}" alt="" loading="lazy" decoding="async">'
            f'{play_icon()}<span class="edge-no">{title}</span></a>'
        )
    out.append("    </div>")
    out.append('    <div class="sprockets"></div>')
    out.append("  </div>")
    out.append("</section>")
    return "\n".join(out)


def roll_nav_html(rolls) -> str:
    links = [
        f'<li><a href="#roll-{r["id"]}"><span>{i}</span>{escape(r["name"])}</a></li>'
        for i, r in enumerate(rolls, 1)
    ]
    links.append(f'<li><a href="#roll-reels"><span>{len(rolls) + 1}</span>Reels and videos</a></li>')
    return "\n".join(links)


def main() -> None:
    photos = load("photos.json")
    rolls = load("rolls.json")
    reels = load("reels.json")

    work = ROOT / "work" / "index.html"
    replace_block(work, "rolls", rolls_html(photos, rolls, reels, "../"))
    replace_block(work, "rollnav", roll_nav_html(rolls))
    replace_block(work, "count", f"{len(photos)} frames, {len(reels)} reels")

    home = ROOT / "index.html"
    replace_block(home, "count", f"See all {len(photos)} frames")
    print(f"Built {len(photos)} photos in {len(rolls)} rolls and {len(reels)} reels.")


if __name__ == "__main__":
    main()
