"""Batch image optimisation with Pillow."""

from .core import OptimizeResult, fit_dimensions, optimize_directory, optimize_image, scan_images

__version__ = "0.1.0"
__all__ = [
    "OptimizeResult",
    "fit_dimensions",
    "optimize_directory",
    "optimize_image",
    "scan_images",
]
