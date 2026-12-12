# cli-image-optimiser

Batch image converter stripping EXIF metadata, resizing variants, and exporting WebP/JPEG/PNG/AVIF within size budgets.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Source photos carry location metadata and oversized dimensions. This optimiser creates clean publishing variants with bounded dimensions and a per-file byte budget.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Optimise one image:

```bash
cli-image-optimiser photo.jpg --output photo.webp --max-width 1600 --quality 82
```

3. Optimise a directory to two formats:

```bash
cli-image-optimiser ./photos --output-dir ./optimised --format webp --also-format jpeg --max-kb 300
```

## Architecture

Images are copied into fresh Pillow images so EXIF and ancillary metadata are not carried forward. Dimensions are fitted to optional bounds, formats are written with Pillow encoders, and JPEG/WebP quality is stepped down until the byte budget is met.

## Usage

```python
from cli_image_optimiser import optimize_image

result = optimize_image("photo.jpg", "photo.webp", max_width=1600, quality=82)
print(result.input_bytes, result.output_bytes)
```

CLI flags: `--output/-o`, `--output-dir`, `--max-width`, `--max-height`, `--quality`, `--format`, repeated `--also-format`, `--max-kb`, and `--json`. AVIF output requires Pillow build support for that format.

## License

Apache-2.0. See [LICENSE](LICENSE).
