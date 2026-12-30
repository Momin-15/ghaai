import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from ..core.db import get_db
from .deps import get_current_user_email

router = APIRouter(prefix="/export", tags=["export"])


def _rows(user: str):
    db = get_db()
    for o in db.observations.find({"owner": user}).sort("created_at", -1):
        yield {
            "field_id": o["field_id"],
            "weed_name": o["weed_name"],
            "severity": o["severity"],
            "notes": o.get("notes", ""),
            "created_at": o["created_at"].isoformat(),
        }


@router.get("/observations.csv")
def export_csv(user: str = Depends(get_current_user_email)):
    """FYP-30: export observations as a CSV report."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["field_id", "weed_name", "severity", "notes", "created_at"])
    writer.writeheader()
    for row in _rows(user):
        writer.writerow(row)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=observations.csv"},
    )


@router.get("/observations.pdf")
def export_pdf(user: str = Depends(get_current_user_email)):
    """FYP-30: export observations as a simple PDF report (no extra PDF
    library dependency -- hand-builds a minimal valid single-page PDF)."""
    lines = ["Observations report", ""]
    for row in _rows(user):
        lines.append(f"{row['created_at']}  {row['field_id']}  {row['weed_name']}  {row['severity']}")

    content_stream = "BT /F1 10 Tf 40 760 Td 14 TL\n"
    for line in lines:
        escaped = line.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
        content_stream += f"({escaped}) Tj T*\n"
    content_stream += "ET"

    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources "
        "<< /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(content_stream)} >>\nstream\n{content_stream}\nendstream",
    ]
    pdf = "%PDF-1.4\n"
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(pdf.encode("latin-1")))
        pdf += f"{i} 0 obj\n{obj}\nendobj\n"
    xref_offset = len(pdf.encode("latin-1"))
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for off in offsets[1:]:
        pdf += f"{off:010} 00000 n \n"
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF"

    return StreamingResponse(
        iter([pdf.encode("latin-1")]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=observations.pdf"},
    )
