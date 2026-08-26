from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import pagesizes
from datetime import datetime
import os
import uuid
import re

def sanitize_pdf_str(s):
    if s is None:
        return "N/A"
    str_val = str(s)
    str_val = (
        str_val.replace("’", "'").replace("‘", "'")
        .replace("“", '"').replace("”", '"')
        .replace("–", "-").replace("—", "-")
        .replace("•", "-")
        .replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        .replace("\u00A0", " ")
    )
    # Strip non-ascii control noise
    clean = re.sub(r"[^\x20-\x7E\n\r\t]", " ", str_val)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean or "N/A"

def add_footer(canvas_obj, doc):
    canvas_obj.saveState()
    canvas_obj.setFont("Helvetica-Oblique", 8)
    canvas_obj.setFillColor(colors.HexColor("#64748b"))
    canvas_obj.drawString(36, 20, "myDoctor AI Clinical Report — For medical decision support only. Always consult a qualified physician.")
    canvas_obj.drawRightString(559, 20, f"Page {doc.page}")
    canvas_obj.setStrokeColor(colors.HexColor("#e2e8f0"))
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(36, 32, 559, 32)
    canvas_obj.restoreState()

def generate_pdf(file_path, patient_data, decision, severity):
    doc = SimpleDocTemplate(
        file_path,
        pagesize=pagesizes.A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=45
    )

    elements = []
    styles = getSampleStyleSheet()

    # Custom Palette
    NAVY = colors.HexColor("#0f172a")
    BLUE = colors.HexColor("#2563eb")
    SLATE = colors.HexColor("#334155")
    MUTED = colors.HexColor("#64748b")
    LIGHT_BG = colors.HexColor("#f8fafc")

    section_style = ParagraphStyle(
        name="SectionHeader",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=NAVY,
        spaceAfter=4
    )

    label_style = ParagraphStyle(
        name="LabelStyle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=SLATE
    )

    value_style = ParagraphStyle(
        name="ValueStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=NAVY
    )

    small_style = ParagraphStyle(
        name="SmallText",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        textColor=MUTED
    )

    # ── Header Banner ────────────────────────────────────────────────────────
    header_title = Paragraph("<b>myDoctor</b><br/><font size=8.5 color='#94a3b8'>AI-POWERED CLINICAL DIAGNOSIS REPORT</font>", label_style)
    case_id = str(uuid.uuid4())[:8].upper()
    header_meta = Paragraph(f"<font color='#cbd5e1'>Case ID: {case_id}<br/>Generated: {datetime.now().strftime('%B %d, %Y · %I:%M %p')}</font>", small_style)

    header_table = Table([[header_title, header_meta]], colWidths=[3.5 * inch, 3.5 * inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('BACKGROUND', (0, 0), (-1, -1), NAVY),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))

    elements.append(header_table)
    elements.append(Spacer(1, 0.15 * inch))

    # ── Section 1: Patient Information ──────────────────────────────────────
    elements.append(Paragraph("PATIENT INFORMATION", section_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))

    p_info_data = [
        [Paragraph("Patient Name:", label_style), Paragraph(sanitize_pdf_str(patient_data.get("name", "Anonymous")), value_style)],
        [Paragraph("Age / Gender:", label_style), Paragraph(f"{patient_data.get('age', 'N/A')} yrs / {patient_data.get('gender', 'N/A')}", value_style)],
        [Paragraph("Reported Symptoms:", label_style), Paragraph(sanitize_pdf_str(decision.get("symptoms_summary", patient_data.get("symptoms", "N/A"))), value_style)],
    ]

    p_info_table = Table(p_info_data, colWidths=[1.8 * inch, 5.2 * inch])
    p_info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(p_info_table)
    elements.append(Spacer(1, 0.15 * inch))

    # ── Section 2: Clinical Assessment & Diagnosis ─────────────────────────
    elements.append(Paragraph("PRIMARY DIAGNOSIS & CLINICAL TRIAGE", section_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))

    diag_data = [
        [Paragraph("Primary Diagnosis:", label_style), Paragraph(sanitize_pdf_str(decision.get("predicted_disease", "N/A")), value_style)],
        [Paragraph("ICD-10 Code:", label_style), Paragraph(sanitize_pdf_str(decision.get("icd10_code", "R69")), value_style)],
        [Paragraph("Triage Risk Level:", label_style), Paragraph(sanitize_pdf_str(severity), value_style)],
        [Paragraph("Clinical Guideline:", label_style), Paragraph(sanitize_pdf_str(decision.get("guideline_citation", "WHO Standard Clinical Guidelines")), value_style)],
    ]

    diag_table = Table(diag_data, colWidths=[1.8 * inch, 5.2 * inch])
    diag_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT_BG),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.3, colors.HexColor("#f1f5f9")),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(diag_table)
    elements.append(Spacer(1, 0.15 * inch))

    # ── Section 3: Medication & Treatment Plan ─────────────────────────────
    elements.append(Paragraph("RECOMMENDED PRESCRIPTION & TREATMENT PLAN", section_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))

    med_data = [
        [Paragraph("Medication:", label_style), Paragraph(sanitize_pdf_str(decision.get("recommended_drug", "N/A")), value_style)],
        [Paragraph("Dosage:", label_style), Paragraph(sanitize_pdf_str(decision.get("dosage", "N/A")), value_style)],
        [Paragraph("Duration:", label_style), Paragraph(sanitize_pdf_str(decision.get("duration", "N/A")), value_style)],
    ]

    med_table = Table(med_data, colWidths=[1.8 * inch, 5.2 * inch])
    med_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(med_table)
    elements.append(Spacer(1, 0.15 * inch))

    # ── Section 4: Lifestyle & Recommendations ─────────────────────────────
    lifestyle_list = decision.get("lifestyle", [])
    if lifestyle_list:
        elements.append(Paragraph("LIFESTYLE & REHABILITATION ADVICE", section_style))
        elements.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=8))
        for item in lifestyle_list:
            elements.append(Paragraph(f"- {sanitize_pdf_str(item)}", value_style))
            elements.append(Spacer(1, 3))
        elements.append(Spacer(1, 0.12 * inch))

    # ── Disclaimer ─────────────────────────────────────────────────────────
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=MUTED, spaceAfter=6))
    elements.append(Paragraph(
        "Notice: This report is generated by an artificial intelligence clinical decision support system. "
        "It is designed to assist healthcare professionals and patients with evidence-based guidance. "
        "Always consult a licensed medical doctor for clinical diagnosis and treatment.",
        small_style
    ))

    doc.build(elements, onFirstPage=add_footer, onLaterPages=add_footer)