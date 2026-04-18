import os
import random
import shutil
import fitz  # PyMuPDF pour PDF
from docx import Document
from io import BytesIO

# Dossiers
CORPUS_DIR = "corpus"
DATA_CLEAN = "data/clean"
DATA_PLAG = "data/plagiarized"

# Création des dossiers s'ils n'existent pas
os.makedirs(DATA_CLEAN, exist_ok=True)
os.makedirs(DATA_PLAG, exist_ok=True)

def extraire_texte(filepath):
    """Extrait le texte d'un fichier PDF, DOCX ou TXT."""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    elif ext == ".pdf":
        texte = ""
        with fitz.open(filepath) as pdf:
            for page in pdf:
                texte += page.get_text()
        return texte

    elif ext == ".docx":
        doc = Document(filepath)
        return "\n".join([p.text for p in doc.paragraphs])

    else:
        print(f"⚠ Format non supporté : {filepath}")
        return None

def generer_plagiat(texte):
    """Simule un plagiat en réorganisant et modifiant légèrement le texte."""
    phrases = texte.split(".")
    random.shuffle(phrases)  # Mélange les phrases
    plagiat = ". ".join(phrases)

    # Remplacer quelques mots par des synonymes simples
    substitutions = {
        "et": "ainsi que",
        "mais": "cependant",
        "car": "puisque",
        "très": "fortement",
        "beaucoup": "énormément",
        "donc": "par conséquent"
    }
    for mot, syn in substitutions.items():
        plagiat = plagiat.replace(f" {mot} ", f" {syn} ")

    return plagiat

# Parcours du corpus
for filename in os.listdir(CORPUS_DIR):
    chemin_fichier = os.path.join(CORPUS_DIR, filename)
    texte = extraire_texte(chemin_fichier)

    if texte and len(texte.strip()) > 50:  # éviter les fichiers vides
        # Sauvegarde original
        clean_path = os.path.join(DATA_CLEAN, filename.replace(".pdf", ".txt").replace(".docx", ".txt"))
        with open(clean_path, "w", encoding="utf-8") as f:
            f.write(texte)

        # Sauvegarde plagiat
        plagiat_texte = generer_plagiat(texte)
        plag_path = os.path.join(DATA_PLAG, filename.replace(".pdf", ".txt").replace(".docx", ".txt"))
        with open(plag_path, "w", encoding="utf-8") as f:
            f.write(plagiat_texte)

        print(f"✅ {filename} → clean + plagiat générés")
    else:
        print(f"⚠ {filename} ignoré (vide ou illisible)")

print("\n🎯 Préparation terminée :")
print(f"- Originaux : {len(os.listdir(DATA_CLEAN))}")
print(f"- Plagiés   : {len(os.listdir(DATA_PLAG))}")
