# app/pdf_generator.py
from __future__ import annotations

from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet


def _draw_wrapped_text(c: canvas.Canvas, text: str, x: float, y: float, width: float, leading: float = 14) -> float:
    """
    Draws wrapped text using ReportLab Paragraph and returns the new y after drawing.
    """
    styles = getSampleStyleSheet()
    style = styles["Normal"]
    style.fontName = "Helvetica"
    style.fontSize = 10
    style.leading = leading

    p = Paragraph(text.replace("\n", "<br/>"), style)
    w, h = p.wrap(width, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def generate_proposal_pdf(
    out_path: str,
    *,
    lot: dict,
    proposal: dict,
    insight: dict,
    vote_count: int,
    generated_date: str,
):
    """
    Creates a 1-page PDF for demo:
      - lot: {"id","address","zoning","ward","community_area_name","lot_sqft", ...}
      - proposal: {"category","title","description"}
      - insight: your /insight response (or a subset)
    """
    c = canvas.Canvas(out_path, pagesize=LETTER)
    width, height = LETTER

    margin = 0.75 * inch
    x = margin
    y = height - margin

    # Header bar
    c.setFillColor(colors.HexColor("#0B3D91"))
    c.rect(0, height - 0.9 * inch, width, 0.9 * inch, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, height - 0.55 * inch, "Lot-to-Life Re-Activator")

    c.setFont("Helvetica", 10)
    c.drawRightString(width - margin, height - 0.55 * inch, "Community-Endorsed Proposal Package")

    # Body start
    y = height - 1.2 * inch
    c.setFillColor(colors.black)

    # Title
    c.setFont("Helvetica-Bold", 14)
    c.drawString(x, y, proposal.get("title", "Untitled Proposal"))
    y -= 18

    c.setFont("Helvetica", 10)
    c.drawString(x, y, f"Category: {proposal.get('category', 'N/A')}   |   Votes: {vote_count}   |   Generated: {generated_date}")
    y -= 16

    # Divider
    c.setStrokeColor(colors.lightgrey)
    c.setLineWidth(1)
    c.line(x, y, width - margin, y)
    y -= 18

    # Lot Facts box
    c.setFillColor(colors.HexColor("#F3F6FA"))
    c.rect(x, y - 110, width - 2 * margin, 110, stroke=0, fill=1)

    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(x + 10, y - 18, "Lot Facts")

    c.setFont("Helvetica", 10)
    lot_id = lot.get("id", "")
    address = lot.get("address", "")
    zoning = lot.get("zoning", "")
    ward = lot.get("ward", "")
    community = lot.get("community_area_name", lot.get("community_area", ""))
    sqft = lot.get("lot_sqft", "")

    c.drawString(x + 10, y - 38, f"Lot ID: {lot_id}")
    c.drawString(x + 200, y - 38, f"Zoning: {zoning}")
    c.drawString(x + 10, y - 54, f"Address: {address}")
    c.drawString(x + 10, y - 70, f"Ward: {ward}   |   Community Area: {community}")
    c.drawString(x + 10, y - 86, f"Lot Size (sqft): {sqft}")

    y -= 130

    # Proposal Description
    c.setFont("Helvetica-Bold", 12)
    c.drawString(x, y, "Proposal Description")
    y -= 14

    desc = proposal.get("description", "").strip() or "No description provided."
    y = _draw_wrapped_text(c, desc, x, y, width - 2 * margin, leading=14)
    y -= 14

    # AI Insight
    c.setFont("Helvetica-Bold", 12)
    c.drawString(x, y, "AI Insight (Feasibility & Suggestions)")
    y -= 14

    suggestions = insight.get("top_suggestions", [])
    if suggestions:
        top = suggestions[0]
        c.setFont("Helvetica-Bold", 10)
        c.drawString(x, y, f"Top suggestion: {top.get('label')} (score {top.get('score')})")
        y -= 12

        c.setFont("Helvetica", 10)
        why_lines = top.get("why", [])
        if why_lines:
            y = _draw_wrapped_text(c, "Why: " + " ".join([f"- {w}" for w in why_lines[:3]]), x, y, width - 2 * margin)
            y -= 6

        watch = top.get("watch_outs", [])
        if watch:
            y = _draw_wrapped_text(c, "Watch-outs: " + " ".join([f"- {w}" for w in watch[:2]]), x, y, width - 2 * margin)
            y -= 6

        improvements = top.get("improvements", [])
        if improvements:
            y = _draw_wrapped_text(c, "Suggested improvements: " + " ".join([f"- {w}" for w in improvements[:3]]), x, y, width - 2 * margin)
            y -= 6
    else:
        y = _draw_wrapped_text(c, "No AI insight available.", x, y, width - 2 * margin)

    # Endorsement footer
    y = max(y, 0.9 * inch)
    c.setStrokeColor(colors.lightgrey)
    c.line(x, 0.75 * inch, width - margin, 0.75 * inch)

    c.setFont("Helvetica", 9)
    c.setFillColor(colors.grey)
    c.drawString(x, 0.55 * inch, "Generated for demo purposes. Data source: Chicago Data Portal. Lot-to-Life Re-Activator.")

    c.save()