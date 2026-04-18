# reports/report_pdf.py
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
import datetime

def generate_pdf_report(analyse, spans):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(595, 842))  # A4
    styles = getSampleStyleSheet()
    story = []

    # --- En-tête ---
    story.append(Paragraph("Rapport d'analyse de plagiat", styles["Title"]))
    story.append(Spacer(1, 20))
    story.append(Paragraph(f"<b>ID analyse :</b> {analyse.id}", styles["Normal"]))
    story.append(Paragraph(f"<b>Utilisateur :</b> {analyse.utilisateur.nom}", styles["Normal"]))
    story.append(Paragraph(f"<b>Document :</b> {analyse.nom_document}", styles["Normal"]))
    story.append(Paragraph(f"<b>Date :</b> {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
    story.append(Paragraph(f"<b>Score :</b> {analyse.score}%", styles["Normal"]))
    story.append(Paragraph(f"<b>Verdict :</b> {analyse.verdict}", styles["Normal"]))
    story.append(Spacer(1, 20))

    # --- Texte analysé avec surlignage ---
    texte = analyse.texte_analyse or ""

    if spans:
        for phrase in spans:
            if phrase.strip() in texte:
                texte = texte.replace(
                    phrase, f'<font backcolor="yellow">{phrase}</font>'
                )

    story.append(Paragraph("<b>Texte analysé :</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(texte, styles["Normal"]))

    doc.build(story)
    buffer.seek(0)
    return buffer
