import io

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

from app.agents.orchestrator import run_clinical_pipeline
from app.ml.tts import synthesize_speech
from app.ml.translator import translate_text
from app.schemas import ConsultRequest

router = APIRouter(prefix="/report", tags=["report"])


def _build_pdf(result: dict, patient_name: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleX", parent=styles["Title"], fontSize=16)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=10)
    body = styles["BodyText"]

    story = [
        Paragraph("Clinical Decision Support -- Consultation Report", title_style),
        Paragraph("Research prototype output. Not a substitute for professional medical advice.", body),
        Spacer(1, 12),
    ]

    if result["status"] == "EMERGENCY_ESCALATION":
        story.append(Paragraph("STATUS: EMERGENCY ESCALATION", h2))
        story.append(Paragraph(result["message"], body))
        story.append(Paragraph(f"Reason: {result['reason']}", body))
        doc.build(story)
        return buf.getvalue()

    diag = result["diagnosis"]
    treat = result["treatment"]
    sev = result["severity"]
    safety = result["final_safety_check"]

    story.append(Paragraph(f"Patient: {patient_name}", body))
    story.append(Paragraph("Predicted Condition", h2))
    story.append(
        Paragraph(
            f"{diag['predicted_disease']} (confidence: {diag['confidence']*100:.1f}%, "
            f"source: {diag['decision_source']}, ICD-10: {diag.get('icd10_code') or 'N/A'})",
            body,
        )
    )

    story.append(Paragraph("Severity", h2))
    story.append(Paragraph(f"{sev['band']} (score {sev['score']}/100). {sev['disclaimer']}", body))

    story.append(Paragraph("Treatment", h2))
    drug = treat.get("drug") or {}
    story.append(Paragraph(f"Recommended drug: {drug.get('drug_name', 'N/A')}", body))
    story.append(Paragraph(f"Dosage: {treat.get('dosage') or 'N/A'}", body))
    if treat.get("substitution_note"):
        story.append(Paragraph(f"Note: {treat['substitution_note']}", body))

    if treat.get("lifestyle"):
        story.append(Paragraph("Lifestyle guidance:", body))
        data = [[li] for li in treat["lifestyle"]]
        t = Table(data, colWidths=[16 * cm])
        t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9)]))
        story.append(t)

    story.append(Paragraph("When to seek care", h2))
    story.append(Paragraph(treat.get("when_to_seek_care") or "N/A", body))

    story.append(Paragraph("Safety Check", h2))
    story.append(Paragraph(f"Action: {safety['action']}", body))
    if safety["triggered_rules"]:
        story.append(Paragraph(f"Rules triggered: {', '.join(safety['triggered_rules'])}", body))
    if safety["warnings"]:
        story.append(Paragraph(f"Warnings: {', '.join(safety['warnings'])}", body))

    doc.build(story)
    return buf.getvalue()


@router.post("/pdf")
def generate_pdf_report(payload: ConsultRequest):
    result = run_clinical_pipeline(
        symptoms=payload.symptoms,
        age=payload.age,
        gender=payload.gender,
        allergies=payload.allergies,
        conditions=payload.conditions,
        current_medications=payload.current_medications,
    )
    pdf_bytes = _build_pdf(result, payload.patient_name or "Anonymous")
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=consultation_report.pdf"},
    )


@router.post("/voice")
def generate_voice_summary(payload: ConsultRequest, lang: str = "en"):
    result = run_clinical_pipeline(
        symptoms=payload.symptoms,
        age=payload.age,
        gender=payload.gender,
        allergies=payload.allergies,
        conditions=payload.conditions,
        current_medications=payload.current_medications,
    )

    if result["status"] == "EMERGENCY_ESCALATION":
        text = result["message"]
    else:
        diag = result["diagnosis"]
        treat = result["treatment"]
        drug = treat.get("drug") or {}
        text = (
            f"Based on your symptoms, the likely condition is {diag['predicted_disease']}. "
            f"Recommended treatment is {drug.get('drug_name', 'a doctor-advised medication')}. "
            f"{treat.get('when_to_seek_care') or ''}"
        )

    # Translate to the requested language BEFORE synthesis -- otherwise
    # the TTS engine tries to pronounce English text using a Tamil/Hindi
    # voice, producing garbled mispronounced English rather than actual
    # Tamil/Hindi speech.
    if lang != "en":
        translation = translate_text(text, lang)
        text = translation["text"]

    try:
        audio_bytes = synthesize_speech(text, lang)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Voice generation failed: {e}")

    return StreamingResponse(
        io.BytesIO(audio_bytes),
        media_type="audio/mpeg",
        headers={"Content-Disposition": "attachment; filename=summary.mp3"},
    )
