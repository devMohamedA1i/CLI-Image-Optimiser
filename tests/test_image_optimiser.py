from PIL import Image

from cli_image_optimiser import fit_dimensions, optimize_directory, optimize_image, scan_images
from cli_image_optimiser.cli import build_parser, main


def make_image(path, size=(100, 50), color=(200, 30, 30)):
    Image.new("RGB", size, color).save(path, format="JPEG")
    return path


def test_fit_dimensions():
    assert fit_dimensions(1000, 500, max_width=100) == (100, 50)
    assert fit_dimensions(100, 50) == (100, 50)


def test_optimize_resizes_and_converts(tmp_path):
    source = make_image(tmp_path / "a.jpg")
    out = tmp_path / "a.webp"
    result = optimize_image(source, out, max_width=50, quality=70)
    assert result.width == 50
    assert out.exists()
    with Image.open(out) as img:
        assert img.size == (50, 25)
        assert not img.getexif()


def test_directory_and_scan(tmp_path):
    make_image(tmp_path / "a.jpg")
    (tmp_path / "notes.txt").write_text("x")
    assert len(scan_images(tmp_path)) == 1
    results = optimize_directory(tmp_path, tmp_path / "out", formats=("webp", "jpeg"))
    assert len(results) == 2
    assert all(r.output_bytes > 0 for r in results)


def test_size_budget_reduces_quality(tmp_path):
    source = make_image(tmp_path / "noise.jpg", size=(200, 200))
    out = tmp_path / "small.webp"
    result = optimize_image(source, out, quality=95, max_bytes=10_000)
    assert result.output_bytes <= 10_000


def test_cli_parser_and_run(tmp_path, capsys):
    source = make_image(tmp_path / "a.jpg")
    out = tmp_path / "a.webp"
    assert main([str(source), "--output", str(out), "--max-width", "10"]) == 0
    assert "bytes" in capsys.readouterr().out
    args = build_parser().parse_args([str(source)])
    assert args.format == "webp"
