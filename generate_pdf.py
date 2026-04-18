from fpdf import FPDF
import os
from datetime import datetime

def generer_rapport_pdf(score, verdict, texte, phrases_suspectes):
    try:
        # Créer le répertoire s’il n’existe pas
        dossier_rapports = os.path.join("static", "rapports")
        os.makedirs(dossier_rapports, exist_ok=True)

        # Nom du fichier avec date/heure
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nom_fichier = f"rapport_{timestamp}.pdf"
        chemin_fichier = os.path.join(dossier_rapports, nom_fichier)

        # Limite du texte affiché si trop long (mais garder le texte complet pour l'analyse)
        texte_affiche = texte
        if len(texte_affiche) > 10000:
            texte_affiche = texte_affiche[:10000] + "\n... [Texte tronqué pour affichage PDF]"

        # Créer le PDF
        pdf = FPDF()
        pdf.add_page()

        # Titre avec fond bleu clair
        pdf.set_fill_color(200, 220, 255)
        pdf.set_font("Arial", style='B', size=14)
        pdf.cell(0, 12, "Rapport de détection de plagiat", ln=True, align="C", fill=True)
        pdf.ln(10)

        # Score et verdict
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, f"Score : {score}%", align="L")
        pdf.multi_cell(0, 10, f"Verdict : {verdict}", align="L")

        # Section des phrases suspectes
        pdf.ln(5)
        pdf.set_font("Arial", style='B', size=12)
        pdf.cell(0, 10, "Phrases suspectes détectées :", ln=True)

        pdf.set_font("Arial", size=11)
        if phrases_suspectes:
            for phrase in phrases_suspectes:
                pdf.set_text_color(220, 50, 50)  # rouge
                pdf.multi_cell(0, 8, f"• {phrase}")
            pdf.set_text_color(0, 0, 0)  # reset noir
        else:
            pdf.multi_cell(0, 8, "Aucune phrase suspecte détectée.")


        # Section texte complet avec surlignage des phrases suspectes
        pdf.ln(8)
        pdf.set_font("Arial", style='B', size=12)
        pdf.cell(0, 10, "Texte analysé :", ln=True)
        pdf.set_font("Arial", size=11)

        # Découper le texte affiché en phrases (simple split, améliorable)
        import re
        phrases = re.split(r'(?<=[.!?])\s+', texte_affiche)
        for phrase in phrases:
            phrase_strip = phrase.strip()
            if phrase_strip and any(phrase_strip in ps or ps in phrase_strip for ps in phrases_suspectes):
                # Surlignage jaune + texte rouge
                pdf.set_fill_color(255, 255, 100)
                pdf.set_text_color(220, 50, 50)
                pdf.multi_cell(0, 8, phrase_strip, fill=True)
                pdf.set_text_color(0, 0, 0)
            else:
                pdf.multi_cell(0, 8, phrase_strip)

        # Sauvegarder le PDF
        pdf.output(chemin_fichier)

        # Retourner un chemin compatible avec Flask
        return f"rapports/{nom_fichier}"

    except Exception as e:
        print("❌ Erreur lors de la génération du PDF :", e)
        return None
