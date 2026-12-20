from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


class CoverageError(ValueError):
    """Raised when the draft input does not match the expected schema."""


SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


@dataclass
class ParagraphCoverage:
    paragraph_id: str
    claim_count: int
    citation_count: int
    coverage_ratio: float
    status: str
    heat: str
    notes: list[str]
    preview: str


def load_document(path: Path) -> dict:
    if path.suffix.lower() != ".json":
        raise CoverageError("Input file must be a .json document.")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CoverageError(f"Invalid JSON: {exc.msg}") from exc
    if not isinstance(payload, dict):
        raise CoverageError("Root document must be a JSON object.")
    title = payload.get("title")
    paragraphs = payload.get("paragraphs")
    if not isinstance(title, str) or not title.strip():
        raise CoverageError("Document must include a non-empty string 'title'.")
    if not isinstance(paragraphs, list) or not paragraphs:
        raise CoverageError("Document must include a non-empty 'paragraphs' array.")
    normalized: list[dict] = []
    for index, paragraph in enumerate(paragraphs, start=1):
        if not isinstance(paragraph, dict):
            raise CoverageError(f"Paragraph {index} must be an object.")
        paragraph_id = paragraph.get("id") or f"p{index}"
        text = paragraph.get("text")
        citations = paragraph.get("citations", [])
        if not isinstance(paragraph_id, str) or not paragraph_id.strip():
            raise CoverageError(f"Paragraph {index} has an invalid 'id'.")
        if not isinstance(text, str) or not text.strip():
            raise CoverageError(f"Paragraph {paragraph_id} must include non-empty 'text'.")
        if not isinstance(citations, list):
            raise CoverageError(f"Paragraph {paragraph_id} must use a list for 'citations'.")
        cleaned_citations: list[dict] = []
        for citation_index, citation in enumerate(citations, start=1):
            if not isinstance(citation, dict):
                raise CoverageError(
                    f"Paragraph {paragraph_id} citation {citation_index} must be an object."
                )
            label = citation.get("label")
            url = citation.get("url")
            if not isinstance(label, str) or not label.strip():
                raise CoverageError(
                    f"Paragraph {paragraph_id} citation {citation_index} needs a non-empty 'label'."
                )
            if url is not None and (not isinstance(url, str) or not url.strip()):
                raise CoverageError(
                    f"Paragraph {paragraph_id} citation {citation_index} has an invalid 'url'."
                )
            cleaned_citations.append({"label": label.strip(), "url": url.strip() if url else None})
        normalized.append(
            {"id": paragraph_id.strip(), "text": text.strip(), "citations": cleaned_citations}
        )
    return {"title": title.strip(), "paragraphs": normalized}


def _estimate_claim_count(text: str) -> int:
    fragments = [part.strip() for part in SENTENCE_RE.split(text) if part.strip()]
    return max(len(fragments), 1)


def _score_paragraph(paragraph: dict) -> ParagraphCoverage:
    claim_count = _estimate_claim_count(paragraph["text"])
    citation_count = len(paragraph["citations"])
    ratio = round(min(citation_count / claim_count, 1.0), 2)
    notes: list[str] = []
    if citation_count == 0:
        status = "missing"
        heat = "red"
        notes.append("No citations were provided for this paragraph.")
    elif ratio < 0.5:
        status = "weak"
        heat = "yellow"
        notes.append("Citation count is low relative to the number of claims.")
    elif claim_count >= 3 and citation_count == 1:
        status = "weak"
        heat = "yellow"
        notes.append("A single source backs a paragraph with several distinct claims.")
    else:
        status = "strong"
        heat = "green"
        notes.append("Coverage is proportionate to the number of claims.")

    if citation_count and citation_count == claim_count:
        notes.append("Each claim can plausibly map to a source.")
    elif citation_count > claim_count:
        notes.append("More citations than claims; check for redundant references.")

    preview = paragraph["text"]
    if len(preview) > 96:
        preview = f"{preview[:93]}..."
    return ParagraphCoverage(
        paragraph_id=paragraph["id"],
        claim_count=claim_count,
        citation_count=citation_count,
        coverage_ratio=ratio,
        status=status,
        heat=heat,
        notes=notes,
        preview=preview,
    )


def analyze_document(document: dict) -> dict:
    rows = [_score_paragraph(paragraph) for paragraph in document["paragraphs"]]
    counts = {"strong": 0, "weak": 0, "missing": 0}
    for row in rows:
        counts[row.status] += 1
    overall_status = "strong"
    if counts["missing"]:
        overall_status = "missing"
    elif counts["weak"]:
        overall_status = "weak"
    average_ratio = round(
        sum(row.coverage_ratio for row in rows) / len(rows),
        2,
    )
    return {
        "title": document["title"],
        "overall_status": overall_status,
        "summary": {
            "paragraph_count": len(rows),
            "strong_count": counts["strong"],
            "weak_count": counts["weak"],
            "missing_count": counts["missing"],
            "average_coverage_ratio": average_ratio,
        },
        "paragraphs": [asdict(row) for row in rows],
    }


def render_markdown_report(report: dict) -> str:
    lines = [
        f"# Citation Coverage Heatmap: {report['title']}",
        "",
        f"- Overall status: `{report['overall_status']}`",
        f"- Paragraphs: `{report['summary']['paragraph_count']}`",
        (
            f"- Strong / weak / missing: `{report['summary']['strong_count']}` / "
            f"`{report['summary']['weak_count']}` / `{report['summary']['missing_count']}`"
        ),
        f"- Average coverage ratio: `{report['summary']['average_coverage_ratio']}`",
        "",
        "| Paragraph | Heat | Status | Claims | Citations | Ratio | Notes | Preview |",
        "| --- | --- | --- | ---: | ---: | ---: | --- | --- |",
    ]
    for paragraph in report["paragraphs"]:
        lines.append(
            "| {paragraph_id} | {heat} | {status} | {claim_count} | {citation_count} | "
            "{coverage_ratio} | {notes} | {preview} |".format(
                paragraph_id=paragraph["paragraph_id"],
                heat=paragraph["heat"],
                status=paragraph["status"],
                claim_count=paragraph["claim_count"],
                citation_count=paragraph["citation_count"],
                coverage_ratio=paragraph["coverage_ratio"],
                notes="; ".join(paragraph["notes"]),
                preview=paragraph["preview"].replace("|", "\\|"),
            )
        )
    return "\n".join(lines) + "\n"
