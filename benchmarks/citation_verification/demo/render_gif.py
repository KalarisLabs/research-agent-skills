"""Render the README demo GIF from a real `verify_citations.py` report.

Statuses, reasons and totals are read from report.json, so the animation cannot claim a result the script did not
give. Only the pacing is edited. Refresh both files with:

    uv run skills/citation-verification/scripts/verify_citations.py benchmarks/citation_verification/demo/refs.bib \
        --json benchmarks/citation_verification/demo/report.json
    uv run benchmarks/citation_verification/demo/render_gif.py
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "skills" / "citation-verification" / "scripts"))

from verify_citations import GOOD, parse_bib  # noqa: E402

W, H = 1200, 675
LEFT, RIGHT = 64, W - 64
BG, INK, MUTED, RULE = "#1c1c1a", "#f1efe8", "#a5a39b", "#3a3a37"
OK, BAD = "#8fd3a8", "#ff8f7a"
COMMAND = "python verify_citations.py refs.bib"
LABELS = {"verified": "Verified", "doi-not-found": "DOI not found", "mismatch": "Wrong paper", "retracted": "Retracted"}
ROW_TOP, ROW_H = 196, 92


def font(families: list[str], size: int, weight: str = "normal") -> ImageFont.FreeTypeFont:
    """Load the first installed family; Matplotlib ships the DejaVu fallback."""
    path = font_manager.findfont(font_manager.FontProperties(family=families, weight=weight))
    return ImageFont.truetype(path, size)


TITLE = font(["Georgia", "DejaVu Serif"], 44)
REF = font(["Segoe UI", "DejaVu Sans"], 24)
STATUS = font(["Segoe UI", "DejaVu Sans"], 24, "bold")
MONO = font(["Consolas", "DejaVu Sans Mono"], 20)


def fit(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont, width: int) -> str:
    """Shorten text with an ellipsis so it fits in `width` pixels."""
    if draw.textlength(text, font=face) <= width:
        return text
    while draw.textlength(text + "…", font=face) > width:
        text = text[:-1]
    return text.rstrip(" ,") + "…"


def reason(result: dict) -> str:
    """Return the script's own first finding, without the similarity score or notice DOI in brackets."""
    if not result["problems"]:
        return "DOI, title, year and first author match the record"
    return re.sub(r"\s*\((?:similarity [\d.]+|notice DOI .*, source [\w-]+)\)", "", result["problems"][0])


def frame(entries: list[dict], results: list[dict], typed: int, done: int, checking: bool, end: bool) -> Image.Image:
    """Draw one frame: `typed` command characters and `done` finished rows."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((LEFT, 40), "Which of these references can you cite?", font=TITLE, fill=INK)
    cursor = "▌" if not end and not done else ""
    d.text((LEFT, 122), f"$ {COMMAND[:typed]}{cursor}", font=MONO, fill=MUTED)
    for i, (entry, result) in enumerate(zip(entries, results, strict=True)):
        y = ROW_TOP + i * ROW_H
        d.line((LEFT, y - 14, RIGHT, y - 14), fill=RULE, width=1)
        d.text((LEFT, y), fit(d, entry["title"], REF, 800), font=REF, fill=INK)
        source = f"{entry['author'].split(',')[0]}, {entry['journal']}, {entry['year']}"
        if i < done:
            good = result["status"] in GOOD
            color = OK if good else BAD
            label = LABELS.get(result["status"], result["status"])
            d.text((RIGHT, y), label, font=STATUS, fill=color, anchor="ra")
            d.text((LEFT, y + 38), fit(d, reason(result), MONO, RIGHT - LEFT), font=MONO, fill=color)
        else:
            d.text((LEFT, y + 38), source, font=MONO, fill=MUTED)
            if checking and i == done:
                d.text((RIGHT, y), "Checking", font=REF, fill=MUTED, anchor="ra")
    d.line((LEFT, ROW_TOP + 4 * ROW_H - 14, RIGHT, ROW_TOP + 4 * ROW_H - 14), fill=RULE, width=1)
    if end:
        bad = sum(r["status"] not in GOOD for r in results)
        summary = f"{len(results)} checked: {len(results) - bad} verified, {bad} need attention"
        d.text((LEFT, 578), summary, font=STATUS, fill=INK)
        d.text((LEFT, 616), "Research Agent Skills: citation-verification", font=MONO, fill=MUTED)
    return img


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "PUBLIC" / "citation-verification-demo.gif")
    args = ap.parse_args(argv)
    entries = parse_bib((HERE / "refs.bib").read_text(encoding="utf-8"))
    results = json.loads((HERE / "report.json").read_text(encoding="utf-8"))
    if [(e["_key"], e["title"], e["doi"]) for e in entries] != [(r["key"], r["title"], r["doi"]) for r in results]:
        print("error: report.json does not match refs.bib; rerun verify_citations.py", file=sys.stderr)
        return 2

    n = len(COMMAND)
    shots = [(frame(entries, results, 0, 0, False, False), 1300)]
    shots += [(frame(entries, results, min(i, n), 0, False, False), 60) for i in range(2, n + 2, 2)]
    for i in range(len(results)):
        shots.append((frame(entries, results, n, i, True, False), 550))
        shots.append((frame(entries, results, n, i + 1, False, False), 900))
    shots.append((frame(entries, results, n, len(results), False, True), 4000))

    palette = shots[-1][0].quantize(colors=64)
    frames = [img.quantize(palette=palette, dither=Image.Dither.NONE) for img, _ in shots]
    frames[0].save(args.out, save_all=True, append_images=frames[1:], duration=[ms for _, ms in shots], loop=0,
                   optimize=True)
    seconds = sum(ms for _, ms in shots) / 1000
    print(f"wrote {args.out} ({args.out.stat().st_size / 1024:.0f} KB, {len(frames)} frames, {seconds:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
