import os
import pickle

DOSSIER_ORIGINAUX = "textes_originaux"
DOSSIER_PLAGIES = "textes_plagies"

textes = []
etiquettes = []

# Ajout des textes originaux (étiquette 0)
for nom_fichier in os.listdir(DOSSIER_ORIGINAUX):
    chemin = os.path.join(DOSSIER_ORIGINAUX, nom_fichier)
    with open(chemin, "r", encoding="utf-8") as f:
        contenu = f.read().strip()
        if contenu:
            textes.append(contenu)
            etiquettes.append(0)

# Ajout des textes plagiés (étiquette 1)
for nom_fichier in os.listdir(DOSSIER_PLAGIES):
    chemin = os.path.join(DOSSIER_PLAGIES, nom_fichier)
    with open(chemin, "r", encoding="utf-8") as f:
        contenu = f.read().strip()
        if contenu:
            textes.append(contenu)
            etiquettes.append(1)

# Sauvegarde du dataset
with open("dataset.pkl", "wb") as f:
    pickle.dump((textes, etiquettes), f)

print(f"✅ Jeu de données créé avec {len(textes)} textes.")
