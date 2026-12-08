"""Pure-Python PDF 1.4 report generator for crop disease detection records."""

from __future__ import annotations

import textwrap
from typing import Any, Dict, List, Optional


def _ascii_safe(text: str) -> str:
    """Normalize text to printable ASCII for standard PDF Type1 Helvetica encoding."""
    cleaned = (
        text.replace("—", "-")
        .replace("–", "-")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("°", " deg ")
    )
    return cleaned.encode("latin-1", errors="ignore").decode("latin-1")


def _pdf_escape(text: str) -> str:
    return (
        _ascii_safe(text)
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def _wrap_lines(lines: List[str], width: int = 86) -> List[str]:
    wrapped: List[str] = []
    for line in lines:
        if not line:
            wrapped.append("")
            continue
        for chunk in textwrap.wrap(line, width=width, break_long_words=True):
            wrapped.append(chunk)
    return wrapped


def _build_pdf_from_lines(title: str, body_lines: List[str]) -> bytes:
    """Render wrapped lines into a valid multi-page A4 PDF 1.4 byte stream."""
    all_lines = _wrap_lines(body_lines, width=84)
    lines_per_page = 46
    pages_content: List[List[str]] = [
        all_lines[i : i + lines_per_page]
        for i in range(0, max(1, len(all_lines)), lines_per_page)
    ]

    objects: List[bytes] = []
    # Object 1: Catalog, Object 2: Pages, Object 3: Font (Helvetica), Object 4: Font Bold
    # Page objects start at index 5 (pairs of Page + Content stream)
    page_ids: List[int] = []
    next_id = 5
    page_streams: List[bytes] = []

    for page_idx, page_lines in enumerate(pages_content, start=1):
        commands: List[str] = [
            "BT",
            "/F2 15 Tf",
            "50 790 Td",
            f"({_pdf_escape(title)}) Tj",
            "/F1 9 Tf",
            "0 -16 Td",
            f"(KisanLeaf AI - Crop Disease Detection Report | Page {page_idx}/{len(pages_content)}) Tj",
            "0 -18 Td",
            "/F1 10 Tf",
        ]
        for line in page_lines:
            if line.startswith("## "):
                commands.append("/F2 11 Tf")
                commands.append(f"({_pdf_escape(line[3:])}) Tj")
                commands.append("/F1 10 Tf")
            else:
                commands.append(f"({_pdf_escape(line)}) Tj")
            commands.append("0 -14 Td")
        commands.append("ET")
        stream_bytes = "\n".join(commands).encode("latin-1")
        page_streams.append(stream_bytes)
        page_ids.append(next_id)
        next_id += 2

    kids_ref = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids_ref}] /Count {len(page_ids)} >>".encode("latin-1"))
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    for idx, pid in enumerate(page_ids):
        content_id = pid + 1
        stream_data = page_streams[idx]
        page_obj = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("latin-1")
        content_obj = (
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("latin-1")
            + stream_data
            + b"\nendstream"
        )
        objects.append(page_obj)
        objects.append(content_obj)

    buffer = bytearray(b"%PDF-1.4\n")
    offsets: List[int] = [0]
    for obj_num, obj_body in enumerate(objects, start=1):
        offsets.append(len(buffer))
        buffer.extend(f"{obj_num} 0 obj\n".encode("latin-1"))
        buffer.extend(obj_body)
        buffer.extend(b"\nendobj\n")

    xref_pos = len(buffer)
    buffer.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    buffer.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buffer.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    buffer.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(buffer)


def build_detection_pdf(
    record: Dict[str, Any],
    advisory: Optional[Dict[str, Any]] = None,
    farmer_name: Optional[str] = None,
) -> bytes:
    """Generate a PDF report for a single crop leaf detection."""
    lines: List[str] = [
        "--------------------------------------------------------------------------------",
        f"Detection ID   : #{record.get('id', '-')}",
        f"Farmer Account : {farmer_name or 'Registered User'}",
        f"Crop Name      : {record.get('crop_name', '-')}",
        f"Condition      : {record.get('disease_name', '-')}",
        f"Plant Status   : {str(record.get('status', '-')).upper()}",
        f"Confidence     : {record.get('confidence_percent', 0)}%",
        f"Checked At     : {record.get('detected_at', '-')}",
        f"Image Ref      : {record.get('image_filename', '-')}",
        "",
    ]

    if advisory:
        lines.append("## Summary")
        lines.append(advisory.get("summary", {}).get("en", ""))
        lines.append("")

        causes = advisory.get("causes", {}).get("en", [])
        if causes:
            lines.append("## Likely Causes")
            lines.extend(f"- {item}" for item in causes)
            lines.append("")

        symptoms = advisory.get("symptoms", {}).get("en", [])
        if symptoms:
            lines.append("## Visible Symptoms")
            lines.extend(f"- {item}" for item in symptoms)
            lines.append("")

        prevention = advisory.get("prevention", {}).get("en", [])
        if prevention:
            lines.append("## Prevention Methods")
            lines.extend(f"- {item}" for item in prevention)
            lines.append("")

        organic = advisory.get("organic_treatments", {}).get("en", [])
        if organic:
            lines.append("## Organic & Cultural Care")
            lines.extend(f"- {item}" for item in organic)
            lines.append("")

        chemical = advisory.get("chemical_options", {}).get("en", [])
        if chemical:
            lines.append("## Chemical Options (Consult Officer First)")
            lines.extend(f"- {item}" for item in chemical)
            lines.append("")

        fert_irr = advisory.get("fertilizer_irrigation", {}).get("en", [])
        if fert_irr:
            lines.append("## Fertilizer & Irrigation Guidance")
            lines.extend(f"- {item}" for item in fert_irr)
            lines.append("")

        disclaimer = advisory.get("disclaimer", {}).get("en", "")
        if disclaimer:
            lines.append("## Important Safety Advisory")
            lines.append(disclaimer)

    return _build_pdf_from_lines(
        f"Crop Disease Report - {record.get('crop_name', '')} ({record.get('disease_name', '')})",
        lines,
    )


def build_history_pdf(
    records: List[Dict[str, Any]],
    farmer_name: Optional[str] = None,
) -> bytes:
    """Generate a summary PDF report covering all detection history records."""
    lines: List[str] = [
        "--------------------------------------------------------------------------------",
        f"Farmer Account : {farmer_name or 'Registered User'}",
        f"Total Records  : {len(records)}",
        "",
    ]

    if not records:
        lines.append("No crop disease detections are currently saved in your history.")
    else:
        for item in records:
            lines.append(
                f"#{item['id']} | {item['crop_name']} - {item['disease_name']} | "
                f"Status: {str(item['status']).upper()} | Confidence: {item['confidence_percent']}%"
            )
            lines.append(
                f"    Date: {item['detected_at']} | Image: {item['image_filename']}"
            )
            lines.append("")

    lines.append("## Important Safety Advisory")
    lines.append(
        "AI predictions are advisory only. Always verify uncertain results and consult a local "
        "agricultural officer or agronomist before applying pesticides or fertilizers."
    )

    return _build_pdf_from_lines("KisanLeaf AI - Detection History Report", lines)
