import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# 📂 Dossiers contenant les textes
CLEAN_DIR = "data/clean"
PLAGIARIZED_DIR = "data/plagiarized"

# Charger les textes et labels
texts = []
labels = []

def lire_textes(dossier, label):
    for fichier in os.listdir(dossier):
        chemin = os.path.join(dossier, fichier)
        if fichier.endswith(".txt"):
            with open(chemin, "r", encoding="utf-8") as f:
                texts.append(f.read())
                labels.append(label)

# 0 = original, 1 = plagié
lire_textes(CLEAN_DIR, 0)
lire_textes(PLAGIARIZED_DIR, 1)

print(f"✅ Corpus chargé : {len(texts)} documents (originaux + plagiés)")

# Créer un pipeline (vectorisation + modèle IA)
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
    ("clf", LogisticRegression(max_iter=1000))
])

# Entraînement du modèle
pipeline.fit(texts, labels)
print("✅ Entraînement terminé.")

# Sauvegarde du pipeline complet
with open("plagiat_model.pkl", "wb") as f:
    pickle.dump(pipeline, f)

print("✅ Modèle sauvegardé dans plagiat_model.pkl")
