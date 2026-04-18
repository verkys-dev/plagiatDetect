# 🔍 PlagiatDetector – Détection de Plagiat par IA

PlagiatDetector est une application web de détection de plagiat destinée au milieu scolaire et professionnel. Elle analyse et compare des documents en s'appuyant sur un corpus de référence, en combinant des techniques d'IA avancées pour fournir un score de similarité précis.

---

## ✨ Fonctionnalités

- **Authentification sécurisée** – Inscription, connexion et déconnexion avec gestion de session (Flask-Login)
- **Rôles utilisateurs** – Compte standard et compte administrateur
- **Upload de documents** – Supporte les formats PDF, Word (.docx) et texte (.txt)
- **Analyse hybride par IA** – Détection basée sur TF-IDF + Logistic Regression + Sentence-BERT
- **Score de similarité** – Résultat clair indiquant le taux de plagiat détecté
- **Mise en évidence des passages suspects** – Les phrases plagiées sont identifiées et surlignées
- **Génération de rapport PDF** – Rapport téléchargeable avec score, verdict et passages suspects
- **Historique des analyses** – Consultation des rapports d'analyse précédents
- **Interface web intuitive** – Dashboard accessible après connexion
- **Déploiement cloud** – Compatible Render (render.yaml + Procfile inclus)

---

## 🧠 Comment fonctionne l'IA ?

PlagiatDetector combine deux approches complémentaires pour une détection précise et robuste :

**1. TF-IDF + Logistic Regression**
- Vectorisation des documents avec TF-IDF (Term Frequency – Inverse Document Frequency)
- Classification par régression logistique pour identifier les passages similaires
- Comparaison cosinus entre le document soumis et chaque fichier du corpus

**2. Sentence-BERT (SBERT)**
- Modèle `paraphrase-multilingual-MiniLM-L12-v2` pour une détection multilingue
- Génère des embeddings sémantiques de phrases
- Détecte le plagiat paraphrasé, même quand les mots sont différents mais le sens identique
- Calcul de similarité cosinus entre les vecteurs de phrases

**Fusion des deux modèles :**
- Score final combiné : 60% Logistic Regression + 40% similarité sémantique SBERT
- TF-IDF capte les similarités lexicales, SBERT capte les similarités sémantiques

---

## 🛠️ Technologies utilisées

| Couche | Technologies |
|--------|-------------|
| Frontend | HTML5, CSS3, JavaScript, Jinja2 |
| Backend | Python, Flask, Flask-Login, Flask-SQLAlchemy, Flask-WTF |
| Machine Learning | Scikit-learn (TF-IDF, LogisticRegression) |
| NLP / Deep Learning | Sentence-BERT (SBERT), Transformers, PyTorch |
| Lecture de documents | PyMuPDF (PDF), python-docx (Word) |
| Base de données | SQLite (dev) / MySQL (prod) |
| Génération PDF | FPDF |
| Déploiement | Gunicorn, Render |

---

## 📁 Structure du projet

```
plagiatDetector/
├── app.py                          # Point d'entrée Flask principal
├── auth.py                         # Blueprint authentification (login, register, logout)
├── models.py                       # Modèles SQLAlchemy (Utilisateur, Historique, Document, Corpus)
├── forms.py                        # Formulaires WTForms (connexion, inscription)
├── analyze.py                      # Analyse hybride TF-IDF + SBERT
├── hybrid_analyzer.py              # Variante de l'analyseur hybride
├── utils.py                        # Fonctions utilitaires (analyse simple)
├── generate_pdf.py                 # Génération des rapports PDF
│
├── templates/                      # Pages HTML (Jinja2)
│   ├── historique.html             # Historique des analyses
│   └── ...
├── static/                         # CSS, JS, images
│   └── rapports/                   # Rapports PDF générés
│
├── corpus/                         # Documents de référence pour la comparaison
├── documents/                      # Documents sources avant conversion
├── documents_a_convertir/          # Documents en attente de traitement
├── uploads/                        # Fichiers uploadés par les utilisateurs
├── rapports/                       # Rapports générés
├── reports/                        # Dossier de rapports alternatif
│
├── model/                          # Modèles IA entraînés
│   ├── plagiat_pipeline.pkl        # Pipeline TF-IDF + LogisticRegression
│   ├── plagiat_model.pkl           # Modèle seul
│   └── vectorizer.pkl              # Vectorizer TF-IDF
│
├── data/                           # Données d'entraînement
│   ├── clean/                      # Textes originaux
│   └── plagiarized/                # Textes plagiés générés
│
├── entrainement_ia/                # Scripts d'entraînement
├── plagiarism_ai/                  # Module IA complémentaire
│
│── Scripts utilitaires
├── train_model.py                  # Entraînement pipeline depuis corpus
├── train_model_local.py            # Entraînement depuis data/clean + data/plagiarized
├── retrain_model.py                # Ré-entraînement du modèle
├── prepare_data.py                 # Préparation des données d'entraînement
├── convertir_vers_corpus.py        # Conversion PDF/DOCX vers corpus TXT
├── decouper_document.py            # Découpage de documents en blocs
├── generate_plagiarized_from_corpus.py  # Génération de variantes plagiées
├── ajouter_admin.py                # Ajout d'un administrateur
├── init_db.py                      # Initialisation de la base de données
├── creer_tables.py                 # Création des tables SQLAlchemy
├── reset_admin.py                  # Réinitialisation mot de passe admin
├── regenerer_pdfs_manquants.py     # Régénération des PDFs manquants
│
│── Tests
├── test_model.py                   # Test du pipeline complet
├── test_model_ia.py                # Test entraînement + sauvegarde modèle
├── test_model_ia_fichier.py        # Test modèle sur un texte
├── test_similarity.py              # Test similarité cosinus
├── test_db.py                      # Test connexion base de données
├── test_original.txt               # Fichier texte original de test
├── test_plagiat.txt                # Fichier texte plagié de test
│
├── data.csv                        # Dataset d'entraînement
├── database.db                     # Base de données SQLite
├── requirements.txt                # Dépendances Python
├── Procfile                        # Démarrage Gunicorn (Render/Heroku)
├── render.yaml                     # Configuration déploiement Render
├── DejaVuSans.ttf                  # Police pour génération PDF
└── .gitignore                      # Fichiers ignorés par Git
```

---

## ⚙️ Installation et configuration

### Prérequis

- Python >= 3.8
- pip
- (Optionnel) MySQL pour la production

### Étapes

1. **Cloner le dépôt**
   ```bash
   git clone https://github.com/verkys-dev/plagiatDetect.git
   cd plagiatDetect
   ```

2. **Créer un environnement virtuel**
   ```bash
   python -m venv env
   source env/bin/activate        # Linux/Mac
   env\Scripts\activate           # Windows
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialiser la base de données**
   ```bash
   python init_db.py
   ```

5. **Créer un compte administrateur**
   ```bash
   python ajouter_admin.py
   ```

6. **Préparer le corpus et entraîner le modèle**
   ```bash
   # Placer vos documents dans le dossier documents/
   python convertir_vers_corpus.py   # Convertit PDF/DOCX en TXT dans corpus/
   python prepare_data.py            # Génère les données d'entraînement
   python train_model.py             # Entraîne et sauvegarde le modèle IA
   ```

7. **Lancer l'application**
   ```bash
   python app.py
   ```
   Accéder à `http://localhost:5000`

---

## 🔄 Fonctionnement général

```
Utilisateur uploade un document (PDF, DOCX, TXT)
        ↓
Flask extrait le texte du fichier
        ↓
Analyse TF-IDF : comparaison avec le corpus (similarité cosinus)
        ↓
Analyse SBERT : embeddings sémantiques + similarité cosinus
        ↓
Logistic Regression : probabilité de plagiat
        ↓
Fusion des scores (60% LR + 40% SBERT)
        ↓
Identification des phrases suspectes
        ↓
Génération du rapport PDF avec passages surlignés
        ↓
Résultat affiché + sauvegardé dans l'historique
```

---

## 🚀 Déploiement sur Render

Le projet est prêt pour un déploiement sur [Render](https://render.com) :

```bash
# Le fichier render.yaml est déjà configuré
# Build : pip install -r requirements.txt
# Start : gunicorn app:app
```

---

## 📸 Aperçu

*(Ajouter ici des captures d'écran de l'application)*

---

## 📄 Licence

Ce projet est développé à des fins éducatives et de recherche.
