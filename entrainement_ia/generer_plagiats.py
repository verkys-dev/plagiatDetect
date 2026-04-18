import os
import random

# Chemin du dossier des textes originaux (fichiers .txt)
DOSSIER_ORIGINAUX = "entrainement_ia/textes_originaux"
DOSSIER_PLAGIES = "entrainement_ia/textes_plagies"

# Assure que le dossier de sortie existe
os.makedirs(DOSSIER_PLAGIES, exist_ok=True)

def generer_plagiat(contenu):
    """Retourne une version artificiellement modifiée (plagiée) du texte."""
    lignes = contenu.splitlines()
    phrases_modifiees = []

    for ligne in lignes:
        ligne = ligne.strip()
        if not ligne:
            continue

        action = random.choice(["supprimer", "paraphraser", "reformuler", "identique"])
        
        if action == "supprimer":
            continue  # on saute la phrase
        elif action == "paraphraser":
            phrases_modifiees.append("Selon une autre source, " + ligne.lower())
        elif action == "reformuler":
            phrases_modifiees.append(ligne.replace("intelligence artificielle", "technologie intelligente"))
        else:
            phrases_modifiees.append(ligne)

    return "\n".join(phrases_modifiees)

def traiter_tous_les_fichiers():
    fichiers = [f for f in os.listdir(DOSSIER_ORIGINAUX) if f.endswith(".txt")]

    for fichier in fichiers:
        chemin = os.path.join(DOSSIER_ORIGINAUX, fichier)
        with open(chemin, "r", encoding="utf-8") as f:
            contenu = f.read()

        contenu_modifie = generer_plagiat(contenu)

        nouveau_nom = f"plagiat_{fichier}"
        chemin_sortie = os.path.join(DOSSIER_PLAGIES, nouveau_nom)

        with open(chemin_sortie, "w", encoding="utf-8") as f:
            f.write(contenu_modifie)

        print(f"✅ Fichier plagié généré : {nouveau_nom}")

if __name__ == "__main__":
    traiter_tous_les_fichiers()
