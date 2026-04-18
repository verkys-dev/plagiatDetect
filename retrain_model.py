import os
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from docx import Document
import PyPDF2


# ----------- lecture fichiers robuste -----------
def lire_fichier(chemin):
    try:
        if not os.path.isfile(chemin):
            return ""

        if chemin.lower().endswith(".txt"):
            with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

        elif chemin.lower().endswith(".pdf"):
            with open(chemin, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                texte = ""
                for page in reader.pages:
                    texte += page.extract_text() or ""
                return texte

        elif chemin.lower().endswith(".docx"):
            doc = Document(chemin)
            return "\n".join([p.text for p in doc.paragraphs])

    except Exception as e:
        print(f"⚠️ Erreur lecture {chemin}: {e}")

    return ""


# ----------- chargement données -----------
documents = []
labels = []

# 🔵 ORIGINAUX
for f in os.listdir("data/clean"):
    path = os.path.join("data/clean", f)

    # filtrer fichiers
    if not f.lower().endswith((".txt", ".pdf", ".docx")):
        continue

    texte = lire_fichier(path)

    if texte and isinstance(texte, str) and len(texte.strip()) > 20:
        documents.append(texte)
        labels.append(0)
    else:
        print(f"⚠️ Fichier ignoré (clean): {f}")


# 🔴 PLAGIÉS
for f in os.listdir("data/plagiarized"):
    path = os.path.join("data/plagiarized", f)

    # filtrer fichiers
    if not f.lower().endswith((".txt", ".pdf", ".docx")):
        continue

    texte = lire_fichier(path)

    if texte and isinstance(texte, str) and len(texte.strip()) > 20:
        documents.append(texte)
        labels.append(1)
    else:
        print(f"⚠️ Fichier ignoré (plagié): {f}")


# ----------- vérification données -----------
print(f"📊 Données chargées : {len(documents)} documents")

if len(documents) < 10:
    raise Exception("❌ Pas assez de données pour entraîner le modèle")


# ----------- vectorisation -----------
vectorizer = TfidfVectorizer(max_features=5000)
X = vectorizer.fit_transform(documents)


# ----------- modèle -----------
model = LogisticRegression(max_iter=1000)
model.fit(X, labels)


# ----------- sauvegarde -----------
os.makedirs("model", exist_ok=True)

with open("model/vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

with open("model/model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Modèle IA entraîné avec succès (clean vs plagiat)")