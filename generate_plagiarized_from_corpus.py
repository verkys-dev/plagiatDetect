import os
import shutil
import random
import re
from pathlib import Path
import fitz  # PyMuPDF
from docx import Document

OUTPUT_CLEAN = "data/clean"
OUTPUT_PLAG = "data/plagiarized"

os.makedirs(OUTPUT_CLEAN, exist_ok=True)
os.makedirs(OUTPUT_PLAG, exist_ok=True)


# ----------- LECTURE MULTI-FORMAT -----------

def lire_fichier(path):
    try:
        if path.lower().endswith(".txt"):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

        elif path.lower().endswith(".pdf"):
            texte = ""
            with fitz.open(path) as doc:
                for page in doc:
                    texte += page.get_text()
            return texte

        elif path.lower().endswith(".docx"):
            doc = Document(path)
            return "\n".join([p.text for p in doc.paragraphs])

        else:
            return ""

    except Exception as e:
        print(f"❌ Erreur lecture {path}: {e}")
        return ""


# ----------- transformations -----------

def supprimer_phrases(texte):
    phrases = re.split(r'(?<=[.!?])\s+', texte)
    if len(phrases) > 2:
        phrases.pop(random.randint(0, len(phrases)-1))
    return " ".join(phrases)


def melanger_texte(texte):
    mots = texte.split()
    random.shuffle(mots)
    return " ".join(mots)


def petit_changement(texte):
    return texte.replace(" est ", " était ").replace(" a ", " avait ")


# ----------- génération -----------

def generer_variantes(texte, n=50):
    variantes = []
    fonctions = [supprimer_phrases, melanger_texte, petit_changement]

    for i in range(n):
        t = texte
        # appliquer 1 à 2 transformations
        for _ in range(random.randint(1, 2)):
            f = random.choice(fonctions)
            t = f(t)
        variantes.append(t)

    return variantes


# ----------- traitement fichier -----------

def traiter_fichier(path):
    nom = Path(path).stem

    texte = lire_fichier(path)

    if not texte or len(texte.strip()) < 50:
        print(f"⚠️ Fichier ignoré (vide ou trop court) : {nom}")
        return

    # sauvegarde version propre
    clean_path = os.path.join(OUTPUT_CLEAN, f"{nom}.txt")
    with open(clean_path, "w", encoding="utf-8") as f:
        f.write(texte)

    variantes = generer_variantes(texte, 50)

    for i, v in enumerate(variantes):
        fname = f"{nom}_plag_{i+1}.txt"
        with open(os.path.join(OUTPUT_PLAG, fname), "w", encoding="utf-8") as f:
            f.write(v)

    print(f"✅ {len(variantes)} variantes générées pour {nom}")


# ----------- lancement -----------

if __name__ == "__main__":
    for fichier in os.listdir("corpus"):
        chemin = os.path.join("corpus", fichier)

        if os.path.isfile(chemin):
            traiter_fichier(chemin)