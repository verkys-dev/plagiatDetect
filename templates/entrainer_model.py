import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Exemple de données
corpus = [
    "Ceci est un document original",
    "Ceci est un document plagié",
    "Un autre document unique",
    "Ce texte est similaire à un autre"
]
labels = [0, 1, 0, 1]  # 1 = plagiat, 0 = non-plagiat

# Vectorisation
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(corpus)

# Entraînement du modèle
model = LogisticRegression()
model.fit(X, labels)

# Sauvegarde
joblib.dump(model, "model/plagiat_model.pkl")
joblib.dump(vectorizer, "model/vectorizer.pkl")
