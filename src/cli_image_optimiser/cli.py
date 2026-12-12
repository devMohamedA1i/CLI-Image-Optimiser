"""CLI for cli-image-optimiser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import optimize_directory, optimize_image


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-image-optimiser",
        description="Strip metadata, resize variants, and convert images within size budgets.",
    )
    p.add_argument("input", type=Path, help="image file or directory")
    p.add_argument("--output", "-o", type=Path, help="output file when input is one image")
    p.add_argument("--output-dir", type=Path, default=Path("optimised"))
    p.add_argument("--max-width", type=int)
    p.add_argument("--max-height", type=int)
    p.add_argument("--quality", type=int, default=82)
    p.add_argument("--format", choices=["webp", "jpeg", "png", "avif"], default="webp")
    p.add_argument(
        "--also-format", action="append", default=[], choices=["webp", "jpeg", "png", "avif"]
    )
    p.add_argument("--max-kb", type=int, help="per-output size budget in KiB")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.input.is_file() and args.output:
            result = optimize_image(
                args.input,
                args.output,
                args.max_width,
                args.max_height,
                args.quality,
                args.format,
                args.max_kb * 1024 if args.max_kb else None,
            )
            payload = [result.to_dict()]
        else:
            formats = [args.format] + [f for f in args.also_format if f != args.format]
            payload = [
                r.to_dict()
                for r in optimize_directory(
                    args.input,
                    args.output_dir,
                    args.max_width,
                    args.max_height,
                    args.quality,
                    tuple(formats),
                    args.max_kb,
                )
            ]
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            for item in payload:
                print(
                    f"{item['source']} -> {item['output']} "
                    f"({item['input_bytes']} -> {item['output_bytes']} bytes)"
                )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
