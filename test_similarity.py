import pickle
from sklearn.metrics.pairwise import cosine_similarity

# Charger le vectorizer (TF-IDF)
with open("vectorizer.pkl", "rb") as f:
    vecteur = pickle.load(f)

# Textes à comparer (deux textes différents, inventés)
texte1 = "Ceci est un texte complètement original, sans aucun plagiat."
texte2 = "L’université d’Abomey-Calavi est une université béninoise."

# Transformation en vecteurs TF-IDF
vec1 = vecteur.transform([texte1])
vec2 = vecteur.transform([texte2])

# Calcul de la similarité
score = cosine_similarity(vec1, vec2)[0][0]
print(f"Score de similarité : {round(score * 100, 2)}%")
