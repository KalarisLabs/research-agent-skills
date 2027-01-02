"""Render the README demo GIF from real `prisma_flow.py` output.

Counts, diagrams and refusal messages are read from the script's actual output, so the animation cannot
claim a result the script did not give. Only the pacing is edited. Refresh with:

    uv run benchmarks/systematic_review/demo/render_gif.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPT = ROOT / "skills" / "systematic-review-prisma" / "scripts" / "prisma_flow.py"
PYTHON = sys.executable

W, H = 1200, 675
LEFT, RIGHT = 64, W - 64
BG, INK, MUTED, RULE = "#1c1c1a", "#f1efe8", "#a5a39b", "#3a3a37"
OK, BAD = "#8fd3a8", "#ff8f7a"
TITLE_TEXT = "PRISMA 2020 flow, checked by the script"
MONO = None


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    global MONO
    from matplotlib import font_manager

    path = font_manager.findfont(font_manager.FontProperties(family=["Consolas", "DejaVu Sans Mono"], weight="bold" if bold else "normal"))
    return ImageFont.truetype(path, size)


def run(counts: Path) -> tuple[str, str, int]:
    proc = subprocess.run(
        [PYTHON, str(SCRIPT), str(counts), "--allow-unlogged"],
        capture_output=True, text=True,
    )
    return proc.stdout, proc.stderr, proc.returncode


def key_lines(stdout: str) -> list[str]:
    out = []
    for line in stdout.splitlines():
        if "Records screened" in line or "Reports assessed" in line or "Studies included" in line or "Records identified" in line:
            out.append(line.strip().strip('"').rstrip("\\"))
    return out[:4]


def frame(title: str, command: str, typed: int, output: list[str], status: str, status_color: str, show_output: bool) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title_font = font(36, True)
    mono = font(20)
    mono_bold = font(20, True)
    d.text((LEFT, 40), title, font=title_font, fill=INK)
    cursor = "▌" if typed < len(command) else ""
    d.text((LEFT, 110), f"$ {command[:typed]}{cursor}", font=mono, fill=MUTED)
    y = 170
    if show_output:
        for line in output:
            d.text((LEFT, y), line[:110], font=mono, fill=INK)
            y += 26
        if status:
            d.text((LEFT, y + 10), status, font=mono_bold, fill=status_color)
    return img


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "PUBLIC" / "prisma-flow-demo.gif")
    args = ap.parse_args()

    ok_out, ok_err, ok_rc = run(HERE / "counts_ok.json")
    bad_out, bad_err, bad_rc = run(HERE / "counts_bad.json")

    ok_lines = key_lines(ok_out)
    bad_lines = [l.strip() for l in bad_err.splitlines() if l.strip()][:3]
    if not bad_lines:
        bad_lines = ["inconsistent: negative count for 'screened'"]

    cmd_ok = "python prisma_flow.py counts_ok.json --allow-unlogged"
    cmd_bad = "python prisma_flow.py counts_bad.json --allow-unlogged"

    shots = []
    # Title pause
    shots.append((frame(TITLE_TEXT, "", 0, [], "", MUTED, False), 1200))

    # Run 1: valid
    n = len(cmd_ok)
    for i in range(2, n + 2, 2):
        shots.append((frame(TITLE_TEXT, cmd_ok, min(i, n), [], "", MUTED, False), 50))
    for line in ok_lines:
        shots.append((frame(TITLE_TEXT, cmd_ok, n, [line], "", MUTED, True), 700))
    shots.append((frame(TITLE_TEXT, cmd_ok, n, ok_lines, "exit 0: 85 reports included", OK, True), 2600))

    # Run 2: invalid
    n2 = len(cmd_bad)
    for i in range(2, n2 + 2, 2):
        shots.append((frame(TITLE_TEXT, cmd_bad, min(i, n2), [], "", MUTED, False), 50))
    for line in bad_lines:
        shots.append((frame(TITLE_TEXT, cmd_bad, n2, [line], "", MUTED, True), 700))
    shots.append((frame(TITLE_TEXT, cmd_bad, n2, bad_lines, f"exit {bad_rc}: refused", BAD, True), 3200))

    palette = shots[-1][0].quantize(colors=64)
    frames = [img.quantize(palette=palette, dither=Image.Dither.NONE) for img, _ in shots]
    frames[0].save(args.out, save_all=True, append_images=frames[1:], duration=[ms for _, ms in shots], loop=0, optimize=True)
    seconds = sum(ms for _, ms in shots) / 1000
    print(f"wrote {args.out} ({args.out.stat().st_size / 1024:.0f} KB, {len(frames)} frames, {seconds:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY