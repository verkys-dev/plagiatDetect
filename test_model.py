import pickle

# Charger le pipeline complet
with open("plagiat_model.pkl", "rb") as f:
    pipeline = pickle.load(f)

# Exemple de texte à analyser
texte_test = """
Grâce à l’IA, les machines peuvent imiter l’intelligence humaine et effectuer des tâches habituellement réalisées par des humains.
"""

prediction = pipeline.predict([texte_test])[0]
proba = pipeline.predict_proba([texte_test])[0][1]

if prediction == 1:
    print(f"🔍 Résultat : Plagiat détecté (Probabilité : {proba*100:.2f}%)")
else:
    print(f"✅ Résultat : Aucun plagiat détecté (Probabilité : {proba*100:.2f}%)")
