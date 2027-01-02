"""Render the README PRISMA demo GIF from real `prisma_flow.py` outputs.

Box labels, counts and error lines are read from the saved outputs (ok.mmd, ok.err, error.mmd, error.err), so the
animation cannot show a result the script did not give. Only the pacing is edited. counts-error.json is
counts-ok.json with one typo: 568 records excluded at screening instead of 468. Refresh the outputs and the GIF with:

    uv run skills/systematic-review-prisma/scripts/prisma_flow.py benchmarks/systematic_review/demo/counts-ok.json \
        -o benchmarks/systematic_review/demo/ok.mmd 2> benchmarks/systematic_review/demo/ok.err
    uv run skills/systematic-review-prisma/scripts/prisma_flow.py benchmarks/systematic_review/demo/counts-error.json \
        -o benchmarks/systematic_review/demo/error.mmd 2> benchmarks/systematic_review/demo/error.err
    uv run benchmarks/systematic_review/demo/render_gif.py

The second command exits with 1, because the counts are inconsistent; that is the point of the demo. prisma_flow.py
exits with 1 exactly when it prints an "inconsistent:" line, so an empty .err file means exit code 0.

Text uses Georgia, Segoe UI and Consolas when matplotlib finds them and DejaVu otherwise, so on a machine without
those fonts the GIF has the same boxes, numbers and timing but different glyphs and bytes.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

W, H = 1200, 675
LEFT, RIGHT = 64, W - 64
BG, INK, MUTED, RULE, BOX = "#1c1c1a", "#f1efe8", "#a5a39b", "#3a3a37", "#262624"
OK, BAD = "#8fd3a8", "#ff8f7a"
# Each row: the database/register step (left), the box beside it (middle), and the step for records found by
# other methods such as citation searching (right), as prisma_flow.py names them in its Mermaid output. The right
# column pairs each step with its side box (P with Q, R with S); its reports join the included box (I).
ROWS = [
    ("A", "B", "O", None),
    ("C", "D", None, None),
    ("E", "F", "P", "Q"),
    ("G", "H", "R", "S"),
    ("I", None, None, None),
]
ROW_TOP, ROW_H, BOX_H = 150, 70, 52
MAIN_X, MAIN_W = LEFT, 410
SIDE_X, SIDE_W = MAIN_X + MAIN_W + 28, 300
OTHER_X = SIDE_X + SIDE_W + 28
OTHER_W = RIGHT - OTHER_X
DEMO = "benchmarks/systematic_review/demo"
SCRIPT = "skills/systematic-review-prisma/scripts/prisma_flow.py"
RUNS = [("ok", "counts-ok.json"), ("error", "counts-error.json")]


def font(families: list[str], size: int, weight: str = "normal") -> ImageFont.FreeTypeFont:
    """Load the first installed family; Matplotlib ships the DejaVu fallback."""
    path = font_manager.findfont(font_manager.FontProperties(family=families, weight=weight))
    return ImageFont.truetype(path, size)


TITLE = font(["Georgia", "DejaVu Serif"], 40)
LABEL = font(["Segoe UI", "DejaVu Sans"], 19)
COUNT = font(["Segoe UI", "DejaVu Sans"], 19, "bold")
STATUS = font(["Segoe UI", "DejaVu Sans"], 22, "bold")
MONO = font(["Consolas", "DejaVu Sans Mono"], 19)
SMALL = font(["Segoe UI", "DejaVu Sans"], 16)
SMALL_COUNT = font(["Segoe UI", "DejaVu Sans"], 16, "bold")
CMD = font(["Consolas", "DejaVu Sans Mono"], 15)


def boxes(mermaid: str) -> dict[str, tuple[str, int]]:
    """Return {node id: (heading, n)} for each box; n is the box's own total, or the sum of its itemised counts."""
    out = {}
    for node, label in re.findall(r'^\s*([A-Z])\["(.*)"\]\s*$', mermaid, flags=re.M):
        lines = label.split("<br/>")
        head = lines[0].rstrip(":")
        totals = [int(v) for v in re.findall(r"\(n = (-?\d+)\)", label)]
        items = [int(v) for v in re.findall(r": n = (-?\d+)", label)]
        if node == "A":  # databases and registers each carry a subtotal
            n = sum(totals)
        elif node == "O":  # records from other methods: name the method, e.g. "Citation searching"
            method = re.findall(r"([^:>]+): n = ", label)
            head, n = (method[0].strip().capitalize() if len(method) == 1 else head), sum(items)
        elif node == "I":  # studies and reports; show the reports count, which the check compares
            head, n = "Reports of included studies", totals[-1]
        else:
            n = totals[0] if totals else sum(items)
        out[node] = (head, n)
    return out


def draw_box(d: ImageDraw.ImageDraw, x: int, y: int, w: int, head: str, n: int, color: str) -> None:
    """Draw one flow box with its heading on the left and its count on the right."""
    d.rounded_rectangle((x, y, x + w, y + BOX_H), radius=8, fill=BOX, outline=color if color != INK else RULE, width=2)
    d.text((x + 16, y + BOX_H // 2), head, font=LABEL, fill=INK, anchor="lm")
    d.text((x + w - 16, y + BOX_H // 2), f"n = {n}", font=COUNT, fill=color, anchor="rm")


def draw_pair(
    d: ImageDraw.ImageDraw, x: int, y: int, w: int, main: tuple[str, int], side: tuple[str, int] | None
) -> None:
    """Draw a two-line box: the heading, then its count and, if given, the count of the box beside it."""
    head, n = main
    d.rounded_rectangle((x, y, x + w, y + BOX_H), radius=8, fill=BOX, outline=BAD if n < 0 else RULE, width=2)
    d.text((x + 14, y + 16), head, font=SMALL, fill=INK, anchor="lm")
    d.text((x + 14, y + 37), f"n = {n}", font=SMALL_COUNT, fill=BAD if n < 0 else INK, anchor="lm")
    if side:
        words = side[0].split(":")[0].lower().replace("reports ", "")
        d.text((x + w - 14, y + 37), f"{words}: n = {side[1]}", font=SMALL, fill=MUTED, anchor="rm")


def command_for(run: int) -> str:
    """The command as it runs from the repository root."""
    return f"uv run {SCRIPT} {DEMO}/{RUNS[run][1]}"


def frame(run: int, typed: int, shown: int, end: bool, data: list[tuple[dict, list[str]]]) -> Image.Image:
    """Draw one frame of run `run`: `typed` command characters, `shown` rows of boxes, and the result if `end`."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((LEFT, 34), "Do your PRISMA counts add up?", font=TITLE, fill=INK)
    command = command_for(run)
    cursor = "▌" if typed < len(command) else ""
    d.text((LEFT, 104), f"$ {command[:typed]}{cursor}", font=CMD, fill=MUTED)
    flow, errors = data[run]
    last_other = None
    for i, (main, side, other, other_side) in enumerate(ROWS[:shown]):
        y = ROW_TOP + i * ROW_H
        head, n = flow[main]
        draw_box(d, MAIN_X, y, MAIN_W, head, n, BAD if n < 0 else INK)
        if i:
            d.line((MAIN_X + 40, y - ROW_H + BOX_H, MAIN_X + 40, y), fill=RULE, width=2)
        if side:
            draw_pair(d, SIDE_X, y, SIDE_W, flow[side], None)
            d.line((MAIN_X + MAIN_W, y + BOX_H // 2, SIDE_X, y + BOX_H // 2), fill=RULE, width=2)
        if other:
            draw_pair(d, OTHER_X, y, OTHER_W, flow[other], flow[other_side] if other_side else None)
            if last_other is not None:
                d.line((OTHER_X + 40, last_other + BOX_H, OTHER_X + 40, y), fill=RULE, width=2)
            last_other = y
        if main == "I" and last_other is not None:  # other-methods reports join the included box
            d.line((OTHER_X + 40, last_other + BOX_H, OTHER_X + 40, y + BOX_H // 2), fill=RULE, width=2)
            d.line((OTHER_X + 40, y + BOX_H // 2, MAIN_X + MAIN_W, y + BOX_H // 2), fill=RULE, width=2)
    if end:
        y = ROW_TOP + len(ROWS) * ROW_H + 4
        if errors:
            d.text((LEFT, y), "Refused (exit 1): the counts do not add up", font=STATUS, fill=BAD)
            for j, line in enumerate(errors):
                d.text((LEFT, y + 36 + j * 26), line, font=MONO, fill=BAD)
        else:
            d.text((LEFT, y), "Diagram written (exit 0): every step adds up", font=STATUS, fill=OK)
            d.text((LEFT, y + 36), "Research Agent Skills: systematic-review-prisma", font=MONO, fill=MUTED)
    return img


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "PUBLIC" / "prisma-flow-demo.gif")
    args = ap.parse_args(argv)
    data = []
    for name, _ in RUNS:
        flow = boxes((HERE / f"{name}.mmd").read_text(encoding="utf-8"))
        errors = [ln.strip() for ln in (HERE / f"{name}.err").read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not {node for row in ROWS for node in row if node} <= flow.keys():
            print(f"error: {name}.mmd is missing flow boxes; rerun prisma_flow.py", file=sys.stderr)
            return 2
        data.append((flow, errors))
    if data[0][1] or not data[1][1]:
        print("error: ok.err should be empty and error.err should list problems; rerun prisma_flow.py", file=sys.stderr)
        return 2

    shots = []
    for run in range(len(RUNS)):
        n = len(command_for(run))
        shots.append((frame(run, 0, 0, False, data), 700 if run else 1000))
        shots += [(frame(run, min(i, n), 0, False, data), 50) for i in range(8, n + 8, 8)]
        shots += [(frame(run, n, rows, False, data), 380) for rows in range(1, len(ROWS) + 1)]
        shots.append((frame(run, n, len(ROWS), True, data), 2600 if run == 0 else 4500))

    ends = [img for img, ms in shots if ms > 2000]  # the two result frames hold every colour used
    sheet = Image.new("RGB", (W, H * len(ends)))
    for i, img in enumerate(ends):
        sheet.paste(img, (0, i * H))
    palette = sheet.quantize(colors=64)
    frames = [img.quantize(palette=palette, dither=Image.Dither.NONE) for img, _ in shots]
    frames[0].save(
        args.out, save_all=True, append_images=frames[1:], duration=[ms for _, ms in shots], loop=0, optimize=True
    )
    seconds = sum(ms for _, ms in shots) / 1000
    print(f"wrote {args.out} ({args.out.stat().st_size / 1024:.0f} KB, {len(frames)} frames, {seconds:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
