# hybrid_analyzer.py
import os
import re
import joblib
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import fitz  # PyMuPDF pour PDF
from docx import Document  # python-docx
from sentence_transformers import SentenceTransformer

# ---------------------------
# CONFIG / CHARGEMENT GLOBAL
# ---------------------------
# Chemins (adapte si besoin)
PIPELINE_PATH = "model/plagiat_pipeline.pkl"   # ton pipeline TF-IDF + LR
CORPUS_DIR = "corpus"

# Charger pipeline principal (TF-IDF + LogisticRegression)
pipeline = joblib.load(PIPELINE_PATH)

# Charger Sentence-BERT (arrière-plan)
semantic_model = None

def get_semantic_model():
    global semantic_model
    if semantic_model is None:
        semantic_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return semantic_model

# Trouver la step TF-IDF dans le pipeline (robuste à différents noms)
def _get_tfidf_step(pl):
    for name in ("tfidfvectorizer", "tfidf", "vectorizer", "tfidfvector"):
        if name in pl.named_steps:
            return pl.named_steps[name]
    for step in pl.named_steps.values():
        if hasattr(step, "transform"):
            return step
    raise RuntimeError("Aucune étape TF-IDF trouvée dans le pipeline. Vérifie named_steps.")

tfidf_step = _get_tfidf_step(pipeline)

# ---------------------------
# UTILITAIRES DE LECTURE/NETTOYAGE
# ---------------------------
def nettoyer_texte(texte):
    texte = texte.lower()
    texte = re.sub(r"\s+", " ", texte)
    texte = re.sub(r"[^\w\s]", "", texte)
    return texte.strip()

def lire_fichier_contenu(path):
    """Lit le contenu brut d’un fichier texte/docx/pdf puis le nettoie."""
    if not os.path.isfile(path):
        return ""
    lower = path.lower()
    try:
        if lower.endswith(".txt"):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                texte = f.read()
        elif lower.endswith(".docx"):
            doc = Document(path)
            texte = "\n".join([para.text for para in doc.paragraphs])
        elif lower.endswith(".pdf"):
            doc = fitz.open(path)
            texte = "\n".join([page.get_text() for page in doc])
        else:
            return ""
    except Exception as e:
        print(f"Erreur lecture {path}: {e}")
        return ""
    return nettoyer_texte(texte)

# ---------------------------
# CACHE DES EMBEDDINGS DU CORPUS
# ---------------------------
CORPUS_TEXTS = []
CORPUS_FILES = []
CORPUS_EMBS = None

def refresh_corpus_embeddings():
    """(Re)charge les textes du dossier CORPUS_DIR et calcule leurs embeddings."""
    global CORPUS_TEXTS, CORPUS_FILES, CORPUS_EMBS
    CORPUS_TEXTS, CORPUS_FILES = [], []
    for nom in sorted(os.listdir(CORPUS_DIR)):
        chemin = os.path.join(CORPUS_DIR, nom)
        if not os.path.isfile(chemin):
            continue
        contenu = lire_fichier_contenu(chemin)
        if contenu and contenu.strip():
            CORPUS_TEXTS.append(contenu)
            CORPUS_FILES.append(nom)
    if CORPUS_TEXTS:
        try:
            CORPUS_EMBS = get_semantic_model().encode(CORPUS_TEXTS, convert_to_numpy=True, show_progress_bar=False)
        except Exception as e:
            print("⚠️ Erreur encodage embeddings corpus :", e)
            CORPUS_EMBS = None
    else:
        CORPUS_EMBS = None

# initial load
try:
    refresh_corpus_embeddings()
except Exception as e:
    print("⚠️ Erreur lors du préchargement des embeddings du corpus :", e)
    CORPUS_TEXTS, CORPUS_FILES, CORPUS_EMBS = [], [], None

# ---------------------------
# FONCTIONS D'ANALYSE
# ---------------------------
def comparer_avec_corpus(texte_analyse):
    """
    Compare le texte (TF-IDF) avec chaque document du dossier 'corpus'
    et retourne le score maximal (en pourcentage) + le nom du fichier le plus similaire.
    """
    corpus_dir = CORPUS_DIR
    score_max, fichier_similaire = 0.0, None

    texte_nettoye = nettoyer_texte(texte_analyse)
    try:
        vecteur_texte = tfidf_step.transform([texte_nettoye])
    except Exception:
        vecteur_texte = pipeline.named_steps[list(pipeline.named_steps.keys())[0]].transform([texte_nettoye])

    for nom_fichier in sorted(os.listdir(corpus_dir)):
        chemin = os.path.join(corpus_dir, nom_fichier)
        contenu = lire_fichier_contenu(chemin)
        if not contenu.strip():
            continue
        vecteur_corpus = tfidf_step.transform([contenu])
        score = cosine_similarity(vecteur_texte, vecteur_corpus)[0][0]
        if score > score_max:
            score_max, fichier_similaire = score, nom_fichier

    return round(score_max * 100, 2), fichier_similaire or "Aucun document similaire"

def analyser_texte(texte):
    """
    Analyse hybride du texte :
    - Similarité TF-IDF
    - Prédiction IA (pipeline LR)
    - Similarité sémantique (Sentence-BERT)
    - Fusion des verdicts
    """
    # --- 1) Similarité TF-IDF ---
    score_tfidf, fichier_similaire = comparer_avec_corpus(texte)
    if score_tfidf > 80:
        verdict_similarity = f"Plagiat détecté avec un score de {score_tfidf}% (Document : {fichier_similaire})"
    elif score_tfidf > 60:
        verdict_similarity = f"Risque modéré de plagiat ({score_tfidf}%)"
    else:
        verdict_similarity = f"Aucun plagiat significatif détecté ({score_tfidf}%)"

    # --- Extraction des phrases suspectes ---
    phrases_suspectes = []
    # Découper le texte en phrases (simplement sur le point, améliorable)
    phrases = [p.strip() for p in re.split(r'[.!?\n]', texte) if len(p.strip()) > 10]
    seuil_tfidf = 0.8  # 80%
    seuil_sem = 0.7    # 70%
    if CORPUS_TEXTS and len(phrases) > 0:
        # Embeddings corpus déjà calculés
        try:
            # TF-IDF
            vecteurs_phrases = tfidf_step.transform(phrases)
            vecteurs_corpus = tfidf_step.transform(CORPUS_TEXTS)
            for i, phrase in enumerate(phrases):
                # Score max TF-IDF avec le corpus
                scores = cosine_similarity(vecteurs_phrases[i], vecteurs_corpus)[0]
                if np.max(scores) > seuil_tfidf:
                    phrases_suspectes.append(phrase)
            # Sémantique (Sentence-BERT)
            emb_phrases = get_semantic_model().encode(phrases, convert_to_numpy=True, show_progress_bar=False)
            sims = cosine_similarity(emb_phrases, CORPUS_EMBS)
            for i, phrase in enumerate(phrases):
                if np.max(sims[i]) > seuil_sem and phrase not in phrases_suspectes:
                    phrases_suspectes.append(phrase)
        except Exception as e:
            print("Erreur extraction phrases suspectes:", e)

    # --- 2) IA (LogisticRegression) ---
    try:
        prediction_proba = pipeline.predict_proba([texte])[0]
        proba_plagiat = float(prediction_proba[1])
    except Exception as e:
        print("⚠️ Erreur predict_proba pipeline :", e)
        proba_plagiat = 0.0

    if score_tfidf > 90:
        verdict_ia = "⚠️ IA ignorée (similarité TF-IDF trop élevée)"
    elif proba_plagiat > 0.6:
        verdict_ia = f"Plagiat détecté par le modèle IA (probabilité : {proba_plagiat*100:.2f}%)"
    else:
        verdict_ia = f"Aucun plagiat détecté par le modèle IA (probabilité : {proba_plagiat*100:.2f}%)"

    # --- 3) Similarité sémantique ---
    verdict_sem, max_sim, fichier_sem = "Corpus vide pour la similarité sémantique.", 0.0, None
    if CORPUS_EMBS is not None and len(CORPUS_EMBS) > 0:
        try:
            emb_texte = get_semantic_model().encode([texte], convert_to_numpy=True, show_progress_bar=False)
            sims = cosine_similarity(emb_texte, CORPUS_EMBS)[0]
            max_sim = float(np.max(sims)) if sims.size > 0 else 0.0
            idx = int(np.argmax(sims)) if sims.size > 0 else None
            fichier_sem = CORPUS_FILES[idx] if idx is not None else None
            verdict_sem = f"Similarité sémantique max : {max_sim*100:.2f}% avec {fichier_sem}"
        except Exception as e:
            print("⚠️ Erreur calcul similarité sémantique :", e)
            verdict_sem = "Erreur lors du calcul de la similarité sémantique."

    # --- 4) Fusion ---
    poids_lr, poids_sem = 0.6, 0.4
    score_sem = max_sim
    proba_finale = (poids_lr * proba_plagiat) + (poids_sem * score_sem)

    if score_tfidf > 90:
        verdict_final = "⚠️ Plagiat très probable (similarité TF-IDF > 90%)"
    elif proba_plagiat > 0.6 and score_sem > 0.7:
        verdict_final = "⚠️ Plagiat confirmé (IA + Similarité sémantique)"
    elif proba_finale > 0.6:
        verdict_final = f"Plagiat probable (score combiné : {proba_finale*100:.2f}%)"
    elif score_sem > 0.8:
        verdict_final = f"Suspicion de plagiat (similarité sémantique élevée : {score_sem*100:.2f}%)"
    else:
        verdict_final = "✅ Aucun plagiat significatif détecté"

    return score_tfidf, verdict_similarity, verdict_ia, verdict_sem, verdict_final, phrases_suspectes
