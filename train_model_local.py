# train_model_local.py
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

def train_model():
    # Chemins vers les dossiers
    original_dir = "data/clean"
    plagiarized_dir = "data/plagiarized"
    model_output_path = "model/plagiat_pipeline.pkl"

    # Chargement des données
    texts = []
    labels = []

    # 0 = texte original
    for filename in os.listdir(original_dir):
        path = os.path.join(original_dir, filename)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            texts.append(f.read())
            labels.append(0)

    # 1 = texte plagié
    for filename in os.listdir(plagiarized_dir):
        path = os.path.join(plagiarized_dir, filename)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            texts.append(f.read())
            labels.append(1)

    # Vérification basique
    print(f"Nombre de textes originaux : {labels.count(0)}")
    print(f"Nombre de textes plagiés : {labels.count(1)}")

    # Définition du pipeline
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=10000, ngram_range=(1, 2))),
        ("lr", LogisticRegression(max_iter=1000))
    ])

    # Entraînement
    pipeline.fit(texts, labels)

    # Sauvegarde
    os.makedirs("model", exist_ok=True)
    joblib.dump(pipeline, model_output_path)

    print(f"✅ Pipeline complet sauvegardé dans '{model_output_path}'")

# Exécution directe
if __name__ == "__main__":
    train_model()
