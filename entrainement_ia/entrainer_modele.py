import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Chargement du dataset
with open("dataset.pkl", "rb") as f:
    textes, etiquettes = pickle.load(f)

# Vectorisation des textes
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(textes)

# Entraînement du modèle
modele = LogisticRegression()
modele.fit(X, etiquettes)

# Sauvegarde du modèle et du vectorizer
with open("model.pkl", "wb") as f:
    pickle.dump(modele, f)

with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("✅ Modèle entraîné et sauvegardé avec succès.")
