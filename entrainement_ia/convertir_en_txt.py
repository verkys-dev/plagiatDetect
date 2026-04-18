import os
from docx import Document
import fitz  # PyMuPDF

DOSSIER_SOURCE = os.path.join(os.path.dirname(__file__), "documents_a_convertir")
DOSSIER_DEST = os.path.join(os.path.dirname(__file__), "textes_originaux")

os.makedirs(DOSSIER_DEST, exist_ok=True)

def convertir_docx_en_txt(path_fichier, nom_sortie):
    doc = Document(path_fichier)
    texte = "\n".join([para.text for para in doc.paragraphs])
    with open(nom_sortie, "w", encoding="utf-8") as f:
        f.write(texte)

def convertir_pdf_en_txt(path_fichier, nom_sortie):
    doc = fitz.open(path_fichier)
    texte = ""
    for page in doc:
        texte += page.get_text()
    with open(nom_sortie, "w", encoding="utf-8") as f:
        f.write(texte)

# Parcours des fichiers du dossier source
for nom_fichier in os.listdir(DOSSIER_SOURCE):
    chemin = os.path.join(DOSSIER_SOURCE, nom_fichier)
    if nom_fichier.endswith(".docx"):
        nom_sortie = os.path.join(DOSSIER_DEST, nom_fichier.replace(".docx", ".txt"))
        convertir_docx_en_txt(chemin, nom_sortie)
        print(f"✅ Converti : {nom_fichier}")
    elif nom_fichier.endswith(".pdf"):
        nom_sortie = os.path.join(DOSSIER_DEST, nom_fichier.replace(".pdf", ".txt"))
        convertir_pdf_en_txt(chemin, nom_sortie)
        print(f"✅ Converti : {nom_fichier}")
    else:
        print(f"❌ Ignoré (extension non prise en charge) : {nom_fichier}")
