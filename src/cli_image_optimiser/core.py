"""Batch image optimisation with Pillow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff"}


@dataclass(frozen=True, slots=True)
class OptimizeResult:
    source: str
    output: str
    width: int
    height: int
    input_bytes: int
    output_bytes: int
    format: str

    def to_dict(self):
        return {
            "source": self.source,
            "output": self.output,
            "width": self.width,
            "height": self.height,
            "input_bytes": self.input_bytes,
            "output_bytes": self.output_bytes,
            "format": self.format,
        }


def fit_dimensions(width, height, max_width=None, max_height=None):
    scale = 1.0
    if max_width and width > max_width:
        scale = min(scale, max_width / width)
    if max_height and height > max_height:
        scale = min(scale, max_height / height)
    return max(1, int(round(width * scale))), max(1, int(round(height * scale)))


def _save_kwargs(fmt, quality):
    if fmt.upper() in {"JPEG", "WEBP"}:
        return {"quality": int(quality), "optimize": True}
    if fmt.upper() == "PNG":
        return {"optimize": True}
    return {}


def optimize_image(
    source, output, max_width=None, max_height=None, quality=82, fmt=None, max_bytes=None
):
    src = Path(source)
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    target_format = (fmt or out.suffix.lstrip(".") or "webp").upper()
    if target_format not in {"JPEG", "WEBP", "PNG", "AVIF"}:
        raise ValueError(f"unsupported output format: {target_format}")
    input_bytes = src.stat().st_size
    with Image.open(src) as image:
        working = image.copy()
        if working.mode not in {"RGB", "RGBA", "L"}:
            working = working.convert("RGBA" if "transparency" in working.info else "RGB")
        width, height = fit_dimensions(working.width, working.height, max_width, max_height)
        if (width, height) != working.size:
            working = working.resize((width, height), Image.LANCZOS)
        # Strip metadata by saving a fresh image without exif/info payloads.
        clean = Image.new(working.mode, working.size)
        clean.paste(working, (0, 0))
        working = clean
        current_quality = int(quality)
        while True:
            working.save(out, format=target_format, **_save_kwargs(target_format, current_quality))
            size = out.stat().st_size
            if max_bytes is None or size <= max_bytes or current_quality <= 35:
                break
            current_quality = max(35, current_quality - 15)
            if target_format not in {"JPEG", "WEBP"}:
                break
        return OptimizeResult(
            str(src),
            str(out),
            working.width,
            working.height,
            input_bytes,
            out.stat().st_size,
            target_format,
        )


def scan_images(root):
    base = Path(root)
    if base.is_file():
        return [base] if base.suffix.lower() in IMAGE_EXTENSIONS else []
    return sorted(
        p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )


def optimize_directory(
    input_dir,
    output_dir,
    max_width=None,
    max_height=None,
    quality=82,
    formats=("webp",),
    max_kb=None,
):
    results = []
    max_bytes = int(max_kb * 1024) if max_kb else None
    for source in scan_images(input_dir):
        for fmt in formats:
            ext = "jpg" if fmt.lower() == "jpeg" else fmt.lower()
            output = Path(output_dir) / source.with_suffix(f".{ext}").name
            try:
                results.append(
                    optimize_image(source, output, max_width, max_height, quality, fmt, max_bytes)
                )
            except Exception as exc:
                results.append(
                    OptimizeResult(
                        str(source),
                        str(output),
                        0,
                        0,
                        source.stat().st_size if source.exists() else 0,
                        0,
                        f"{fmt}: error: {exc}",
                    )
                )
    return results
