import os
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

# 📂 Chemin du corpus
corpus_dir = "corpus"
data = []

# 1. Ajouter les fichiers du corpus comme exemples de plagiat (label 1)
for filename in os.listdir(corpus_dir):
    path = os.path.join(corpus_dir, filename)
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            texte = f.read().strip()
            if texte:
                data.append([texte, 1])
    except:
        pass

# 2. Ajouter quelques exemples de texte non plagiés (label 0)
exemples_non_plagiat = [
    "Ceci est un texte totalement original et unique.",
    "Le chat saute par-dessus le mur en briques rouges.",
    "La programmation en Python est amusante et utile.",
    "Un jour, un homme partit à l'aventure dans la montagne."
]
for texte in exemples_non_plagiat:
    data.append([texte, 0])

# 3. Créer le DataFrame et sauvegarder le CSV
df = pd.DataFrame(data, columns=["texte", "label"])
df.to_csv("data.csv", index=False)

print("✅ data.csv créé avec", len(df), "lignes.")

# 4. Créer et entraîner le pipeline
pipeline = Pipeline([
    ("tfidfvectorizer", TfidfVectorizer()),
    ("logreg", LogisticRegression(max_iter=1000))
])

pipeline.fit(df["texte"], df["label"])

# 5. Sauvegarder le modèle complet
os.makedirs("model", exist_ok=True)
joblib.dump(pipeline, "model/plagiat_pipeline.pkl")

print("✅ Modèle entraîné et sauvegardé dans model/plagiat_pipeline.pkl")
