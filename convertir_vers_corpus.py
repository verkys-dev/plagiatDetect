import os
import fitz  # pip install pymupdf
from docx import Document  # pip install python-docx

# Dossiers d'entrée et de sortie
DOSSIER_ENTREE = "documents"
DOSSIER_SORTIE = "corpus"

# Crée le dossier de sortie s'il n'existe pas
os.makedirs(DOSSIER_SORTIE, exist_ok=True)

def convertir_pdf_en_txt(chemin_fichier, nom_sortie):
    try:
        doc = fitz.open(chemin_fichier)
        texte = ""
        for page in doc:
            texte += page.get_text()
        doc.close()
        with open(os.path.join(DOSSIER_SORTIE, nom_sortie), "w", encoding="utf-8") as f:
            f.write(texte)
        print(f"✅ PDF converti : {nom_sortie}")
    except Exception as e:
        print(f"❌ Erreur PDF {chemin_fichier} : {e}")

def convertir_docx_en_txt(chemin_fichier, nom_sortie):
    try:
        doc = Document(chemin_fichier)
        texte = "\n".join([para.text for para in doc.paragraphs])
        with open(os.path.join(DOSSIER_SORTIE, nom_sortie), "w", encoding="utf-8") as f:
            f.write(texte)
        print(f"✅ DOCX converti : {nom_sortie}")
    except Exception as e:
        print(f"❌ Erreur DOCX {chemin_fichier} : {e}")

# Parcours des fichiers dans le dossier d’entrée
for fichier in os.listdir(DOSSIER_ENTREE):
    chemin_complet = os.path.join(DOSSIER_ENTREE, fichier)
    nom_sortie = os.path.splitext(fichier)[0] + ".txt"

    if fichier.lower().endswith(".pdf"):
        convertir_pdf_en_txt(chemin_complet, nom_sortie)
    elif fichier.lower().endswith(".docx"):
        convertir_docx_en_txt(chemin_complet, nom_sortie)
    else:
        print(f"⚠️ Format non pris en charge : {fichier}")
