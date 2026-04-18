import os
import re

# Ajoutez les dépendances selon les formats que vous utilisez
import fitz  # pour PDF - pip install pymupdf
from docx import Document  # pour DOCX - pip install python-docx

DOSSIER_SORTIE = "corpus"
os.makedirs(DOSSIER_SORTIE, exist_ok=True)

def lire_txt(chemin):
    with open(chemin, "r", encoding="utf-8") as f:
        return f.read()

def lire_pdf(chemin):
    texte = ""
    doc = fitz.open(chemin)
    for page in doc:
        texte += page.get_text()
    return texte

def lire_docx(chemin):
    doc = Document(chemin)
    return "\n".join([p.text for p in doc.paragraphs])

def decouper_en_blocs(texte, mots_par_bloc=300):
    mots = texte.split()
    blocs = [' '.join(mots[i:i + mots_par_bloc]) for i in range(0, len(mots), mots_par_bloc)]
    return blocs

def enregistrer_blocs(blocs):
    for i, bloc in enumerate(blocs, start=1):
        chemin = os.path.join(DOSSIER_SORTIE, f"original_{i}.txt")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(bloc)
    print(f"✅ {len(blocs)} blocs originaux enregistrés dans {DOSSIER_SORTIE}/")

# Choisir ici le fichier à découper
chemin_fichier = "documents/document_test.pdf"  # ou .docx ou .txt

if chemin_fichier.endswith(".pdf"):
    texte = lire_pdf(chemin_fichier)
elif chemin_fichier.endswith(".docx"):
    texte = lire_docx(chemin_fichier)
elif chemin_fichier.endswith(".txt"):
    texte = lire_txt(chemin_fichier)
else:
    raise Exception("❌ Format de fichier non supporté.")

# Découper puis enregistrer
blocs = decouper_en_blocs(texte)
enregistrer_blocs(blocs)
