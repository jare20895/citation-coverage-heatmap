"""citation_coverage_heatmap package."""

from .core import CoverageError, analyze_document, load_document, render_markdown_report

__all__ = [
    "CoverageError",
    "analyze_document",
    "load_document",
    "render_markdown_report",
]
