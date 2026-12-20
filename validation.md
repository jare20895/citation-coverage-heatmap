# Validation

- [x] Installed the package locally with `python -m pip install -e .`.
  Input:
  local project checkout.
  Output:
  editable install completed successfully for `citation-coverage-heatmap-0.1.0`.
  Why this matters:
  confirms the package metadata and CLI entry point are valid.

- [x] Ran `python -m pytest -q`.
  Input:
  test suite covering happy-path JSON output, Markdown output, weak-coverage detection, invalid schema handling, and non-JSON rejection.
  Output:
  `5 passed in 0.76s`.
  Why this matters:
  verifies the core scoring logic and error handling from a clean local checkout flow.

- [x] Ran `python -m ruff check .`.
  Input:
  repository source, tests, and examples.
  Output:
  `All checks passed!`
  Why this matters:
  confirms the shipped Python code is lint-clean.

- [x] Ran `citation-heatmap analyze examples/happy_document.json --output examples/generated_report.json`.
  Input:
  the three-paragraph fixture in `examples/happy_document.json`.
  Output:
  a JSON report with overall status `missing`, summary counts `2/0/1`, and paragraph-level ratios matching the expected fixture.
  Why this matters:
  shows the machine-readable workflow output works through the installed CLI.

- [x] Ran `citation-heatmap analyze examples/happy_document.json --format markdown --output examples/generated_report.md`.
  Input:
  the same happy-path fixture.
  Output:
  a Markdown heatmap table summarizing strong, weak, and missing citation coverage by paragraph.
  Why this matters:
  confirms the reviewer-facing report path works and stays aligned with the JSON output.

- [x] Ran `diff -u examples/expected_report.json examples/generated_report.json` and `diff -u examples/expected_report.md examples/generated_report.md`.
  Input:
  generated outputs from the CLI and checked-in expected artifacts.
  Output:
  both diffs returned no output.
  Why this matters:
  proves the example artifacts and the live CLI output match exactly.
