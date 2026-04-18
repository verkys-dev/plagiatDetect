import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

# Chargement du modèle et du vectorizer
model = joblib.load("model/plagiat_model.pkl")  # Vérifie bien que le fichier existe
vectorizer = joblib.load("model/vectorizer.pkl")

def analyser_texte(texte):
    """
    Analyse un texte et retourne un verdict + score de similarité.
    """
    try:
        # Vectorisation du texte soumis
        vect = vectorizer.transform([texte])
        score = model.predict_proba(vect)[0][1] * 100  # Score de similarité (entre 0 et 100)

        if score > 60:
            verdict = f"Plagiat détecté avec un score de {score:.2f}%"
        else:
            verdict = f"Pas de plagiat détecté. Score de {score:.2f}%"
        
        return verdict, float(np.round(score, 2))

    except Exception as e:
        return f"Erreur pendant l’analyse : {str(e)}", 0.0
