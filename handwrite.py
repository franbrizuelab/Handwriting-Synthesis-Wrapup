#!/usr/bin/env python
"""
CLI wrapper to generate handwriting using the bundled pretrained checkpoint.

Output is SVG (native renderer). A PNG option will be added by converting SVG->PNG.
"""

import argparse
import os
import subprocess
import textwrap
from typing import Optional

from demo import Hand


def _read_text(args: argparse.Namespace) -> str:
    if args.text_file:
        with open(args.text_file, "r", encoding="utf-8") as f:
            return f.read()
    if args.text is not None:
        return args.text
    raise SystemExit("Provide --text or --text-file")


def _to_lines(text: str, wrap: bool) -> list:
    # Normalize newlines and preserve blank lines.
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines = []
    for line in raw_lines:
        if line.strip() == "":
            lines.append("")
            continue
        if wrap:
            lines.extend(textwrap.wrap(line, width=75, break_long_words=False, break_on_hyphens=False))
        else:
            lines.append(line)
    return lines


def _export_png_with_inkscape(svg_path: str, png_path: str, dpi: int, background: str) -> None:
    if background not in {"white", "transparent"}:
        raise ValueError("background must be 'white' or 'transparent'")
    bg = "white" if background == "white" else "#000000"
    bg_opacity = "1" if background == "white" else "0"

    # Inkscape >= 1.0 CLI:
    #   inkscape in.svg --export-type=png --export-filename=out.png --export-dpi=300
    cmd_new = [
        "inkscape",
        svg_path,
        "--export-type=png",
        f"--export-filename={png_path}",
        f"--export-dpi={dpi}",
        f"--export-background={bg}",
        f"--export-background-opacity={bg_opacity}",
    ]
    # Inkscape 0.92 CLI:
    #   inkscape in.svg --export-png=out.png --export-dpi=300
    cmd_old = [
        "inkscape",
        svg_path,
        f"--export-png={png_path}",
        f"--export-dpi={dpi}",
        f"--export-background={bg}",
        f"--export-background-opacity={bg_opacity}",
    ]

    try:
        subprocess.run(
            cmd_new,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        return
    except FileNotFoundError:
        raise SystemExit("inkscape not found. Are you running inside the provided container?")
    except subprocess.CalledProcessError:
        # Retry with the legacy CLI.
        subprocess.run(cmd_old, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate handwritten SVG using a pretrained TF1 model.")
    parser.add_argument("--text", type=str, default=None, help="Text to render. Use \\n for newlines.")
    parser.add_argument("--text-file", type=str, default=None, help="Path to UTF-8 text file to render.")
    parser.add_argument("--out", type=str, required=True, help="Output filename: out.svg or out.png")

    parser.add_argument("--bias", type=float, default=0.75, help="Controls neatness. Higher is neater.")
    parser.add_argument("--style", type=int, default=None, help="Style index (0-12). Omit for unprimed style.")
    parser.add_argument("--no-wrap", action="store_true", help="Do not auto-wrap lines to 75 chars.")

    parser.add_argument("--stroke-color", type=str, default="black", help="SVG stroke color.")
    parser.add_argument("--stroke-width", type=float, default=2.0, help="SVG stroke width.")
    parser.add_argument("--dpi", type=int, default=300, help="PNG export DPI (when --out ends with .png).")
    parser.add_argument(
        "--background",
        type=str,
        default="white",
        choices=["white", "transparent"],
        help="PNG background (when --out ends with .png).",
    )
    parser.add_argument("--keep-svg", action="store_true", help="Keep the intermediate SVG when exporting PNG.")
    args = parser.parse_args()

    text = _read_text(args)
    lines = _to_lines(text, wrap=not args.no_wrap)

    out = args.out
    out_lower = out.lower()
    if not (out_lower.endswith(".svg") or out_lower.endswith(".png")):
        raise SystemExit("--out must end with .svg or .png")

    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    biases = [float(args.bias) for _ in lines]
    styles = [int(args.style) for _ in lines] if args.style is not None else None
    stroke_colors = [args.stroke_color for _ in lines]
    stroke_widths = [float(args.stroke_width) for _ in lines]

    svg_path: str
    png_path: Optional[str] = None
    if out_lower.endswith(".svg"):
        svg_path = out
    else:
        png_path = out
        svg_path = os.path.splitext(out)[0] + ".svg"

    hand = Hand()
    hand.write(
        filename=svg_path,
        lines=lines,
        biases=biases,
        styles=styles,
        stroke_colors=stroke_colors,
        stroke_widths=stroke_widths,
    )

    if png_path is not None:
        _export_png_with_inkscape(
            svg_path=svg_path,
            png_path=png_path,
            dpi=int(args.dpi),
            background=str(args.background),
        )
        if not args.keep_svg:
            try:
                os.remove(svg_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()


