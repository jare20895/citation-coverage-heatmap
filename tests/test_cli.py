from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    command = [
        sys.executable,
        "-m",
        "citation_coverage_heatmap.cli",
        *args,
    ]
    return subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_json_report_matches_expected_output(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    result = run_cli(
        "analyze",
        "examples/happy_document.json",
        "--output",
        str(output),
    )
    assert result.returncode == 0, result.stderr
    expected = json.loads((ROOT / "examples" / "expected_report.json").read_text())
    actual = json.loads(output.read_text())
    assert actual == expected


def test_markdown_report_matches_expected_output(tmp_path: Path) -> None:
    output = tmp_path / "report.md"
    result = run_cli(
        "analyze",
        "examples/happy_document.json",
        "--format",
        "markdown",
        "--output",
        str(output),
    )
    assert result.returncode == 0, result.stderr
    expected = (ROOT / "examples" / "expected_report.md").read_text()
    assert output.read_text() == expected


def test_edge_document_marks_single_source_multi_claim_paragraph_as_weak() -> None:
    result = run_cli("analyze", "examples/edge_document.json")
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    statuses = {item["paragraph_id"]: item["status"] for item in payload["paragraphs"]}
    assert statuses["p2"] == "weak"
    assert payload["summary"]["missing_count"] == 0


def test_invalid_document_returns_machine_readable_error() -> None:
    result = run_cli("analyze", "examples/invalid_document.json")
    assert result.returncode == 2
    payload = json.loads(result.stderr)
    assert payload["code"] == "invalid_input"
    assert "citations" in payload["error"]


def test_non_json_input_is_rejected() -> None:
    result = run_cli("analyze", "README.md")
    assert result.returncode == 2
    payload = json.loads(result.stderr)
    assert payload["code"] == "invalid_input"
    assert payload["error"] == "Input file must be a .json document."
