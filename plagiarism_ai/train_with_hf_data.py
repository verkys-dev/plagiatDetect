# plagiarism_ai/train_with_hf_data.py

import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from plagiarism_ai.dataset_builder import build_dataset

# Créer le dossier 'model/' s'il n'existe pas
os.makedirs("model", exist_ok=True)

# Charger et préparer les données
print("📦 Construction du dataset...")
df = build_dataset(max_samples=1000)

# Combiner les textes (texte original + texte plagié s’il existe)
df["full_text"] = df["text"] + " " + df["text_plagiarized"].fillna("")
texts = df["full_text"].tolist()
labels = df["label"].tolist()

# Vectorisation TF-IDF
print("📐 Vectorisation TF-IDF...")
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(texts)

# Entraînement du modèle
print("🤖 Entraînement du modèle...")
model = LogisticRegression(max_iter=1000)
model.fit(X, labels)

# Évaluation rapide
X_train, X_test, y_train, y_test = train_test_split(X, labels, test_size=0.2, random_state=42)
accuracy = model.score(X_test, y_test)
print(f"✅ Précision du modèle sur les données de test : {accuracy:.2%}")

# Sauvegarde
print("💾 Sauvegarde des fichiers...")
with open("model/plagiat_model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("model/vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("✅ Modèle et vectoriseur enregistrés dans /model")
