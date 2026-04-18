import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Jeu de données fictif
corpus = [
    "Ce document est original",
    "Ceci est un exemple de plagiat",
    "Un autre texte non plagié",
    "Ce contenu est similaire à un autre"
]
labels = [0, 1, 0, 1]

# Vectorisation
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(corpus)

# Modèle
model = LogisticRegression()
model.fit(X, labels)

# Sauvegarde
joblib.dump(model, "model/plagiat_model.pkl")
joblib.dump(vectorizer, "model/vectorizer.pkl")
