# citation-coverage-heatmap

`citation-coverage-heatmap` is a local Python CLI that scores paragraph-level citation coverage for a draft document and renders either a machine-readable JSON report or a Markdown heatmap for review.

## Safe Public Boundary

- Visualization only
- Local file processing only
- No citation enforcement platform
- No document editing or automatic source insertion

## Input Shape

The CLI expects a JSON document with this structure:

```json
{
  "title": "Draft title",
  "paragraphs": [
    {
      "id": "p1",
      "text": "Paragraph text with one or more claims.",
      "citations": [
        {
          "label": "Source name",
          "url": "https://example.com/source"
        }
      ]
    }
  ]
}
```

Rules:
- `title` must be a non-empty string
- `paragraphs` must be a non-empty array
- each paragraph needs non-empty `id` and `text`
- `citations` must be a list of objects with a non-empty `label`
- `url` is optional

## Coverage Heuristic

The tool estimates claim count from sentence boundaries and compares that count with the number of citations:

- `strong`: citations are proportionate to claims
- `weak`: some citation support exists but likely does not cover all claims
- `missing`: no citations were provided

This is a deterministic review aid, not a truth engine.

## Usage

Install locally:

```bash
python -m pip install -e .
```

Analyze a document and print JSON:

```bash
citation-heatmap analyze examples/happy_document.json
```

Write a Markdown heatmap:

```bash
citation-heatmap analyze examples/happy_document.json --format markdown --output examples/generated_report.md
```

## Output

JSON output includes:
- overall document status
- aggregate counts for strong, weak, and missing coverage
- paragraph-level claim counts, citation counts, ratios, notes, and preview text

Markdown output includes:
- summary metrics
- a table that acts as a heatmap for paragraph review

## Examples

- [happy_document.json](examples/happy_document.json)
- [edge_document.json](examples/edge_document.json)
- [invalid_document.json](examples/invalid_document.json)
- [expected_report.json](examples/expected_report.json)
- [expected_report.md](examples/expected_report.md)

## Non-Goals

- scoring factual truth
- validating that a cited source actually supports a claim
- inserting citations back into the draft
- integrating with hosted editorial systems or review queues
