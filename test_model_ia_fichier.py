import pickle

# Chemins des fichiers
model_path = "model.pkl"
vectorizer_path = "vectorizer.pkl"

# Exemple de texte original ou plagié
texte_a_tester = """
L’intelligence artificielle est un domaine en pleine expansion qui permet aux machines de simuler certaines capacités humaines.
Elle est utilisée dans divers domaines comme la médecine, l’éducation, ou encore la finance.
"""

# Charger le modèle IA (LogisticRegression) et le vectorizer TF-IDF
with open(model_path, "rb") as f:
    modele = pickle.load(f)

with open(vectorizer_path, "rb") as f:
    vecteur = pickle.load(f)

# Transformer le texte
vecteur_texte = vecteur.transform([texte_a_tester])

# Prédire avec le modèle
prediction = modele.predict(vecteur_texte)[0]
proba = modele.predict_proba(vecteur_texte)[0]

# Affichage du résultat
print("🧠 Résultat du modèle IA :")
print("Texte :", texte_a_tester.strip())
print("➡️ Verdict :", "PLAGIAT détecté" if prediction == 1 else "Aucun plagiat détecté")
print(f"Probabilité : Original = {round(proba[0]*100, 2)}%, Plagié = {round(proba[1]*100, 2)}%")
