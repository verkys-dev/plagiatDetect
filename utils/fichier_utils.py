import PyPDF2
import docx
from io import BytesIO

def extraire_contenu_fichier(fichier):
    nom = fichier.filename.lower()

    if nom.endswith(".pdf"):
        return extraire_texte_pdf(fichier)
    elif nom.endswith(".docx"):
        return extraire_texte_docx(fichier)
    elif nom.endswith(".txt"):
        return fichier.read().decode("utf-8", errors="ignore")
    else:
        raise ValueError("Format de fichier non pris en charge.")

def extraire_texte_pdf(fichier):
    contenu = ""
    try:
        lecteur = PyPDF2.PdfReader(fichier)
        for page in lecteur.pages:
            contenu += page.extract_text() or ""
        return contenu
    except Exception as e:
        raise ValueError(f"Erreur lors de la lecture du PDF : {str(e)}")

def extraire_texte_docx(fichier):
    contenu = ""
    try:
        doc = docx.Document(BytesIO(fichier.read()))
        for para in doc.paragraphs:
            contenu += para.text + "\n"
        return contenu
    except Exception as e:
        raise ValueError(f"Erreur lors de la lecture du fichier DOCX : {str(e)}")
