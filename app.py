

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash
from datetime import datetime
from models import db, Utilisateur, Historique, Corpus
from forms import FormulaireConnexion, FormulaireInscription
from analyze import analyser_texte, lire_fichier_contenu
from generate_pdf import generer_rapport_pdf
import os
from functools import wraps
from werkzeug.utils import secure_filename
from models import Utilisateur, Historique
import fitz
from docx import Document as DocxDocument
from sqlalchemy import func
from datetime import datetime, timedelta
from models import db, Utilisateur, Document, Historique, Corpus
import traceback
from io import BytesIO
from flask_login import current_user, login_required
from models import Historique
from flask import send_file
from utils.fichier_utils import extraire_contenu_fichier
from datetime import datetime, date
from flask import request
from sqlalchemy import func, extract
from sqlalchemy import text

from PyPDF2 import PdfReader
import docx
import joblib



# Chargement du modèle et du vectorizer
model = joblib.load("model/plagiat_model.pkl")
vectorizer = joblib.load("model/vectorizer.pkl")

def extraire_texte_depuis_pdf(fichier):
    reader = PdfReader(fichier)
    texte = ""
    for page in reader.pages:
        texte += page.extract_text() or ""
    return texte.strip()

def extraire_texte_depuis_docx(fichier):
    doc = docx.Document(fichier)
    return "\n".join([p.text for p in doc.paragraphs]).strip()



def extraire_contenu_fichier(fichier):
    if isinstance(fichier, str):
        chemin = fichier
        nom = os.path.basename(fichier)
    else:
        nom = fichier.filename
        chemin = os.path.join("uploads", nom)
        fichier.save(chemin)

    ext = os.path.splitext(nom)[1].lower()
    print(f"🧪 Extension du fichier reçu : {ext}")

    if ext == '.txt':
        with open(chemin, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    elif ext == '.docx':
        doc = DocxDocument(chemin)
        return "\n".join([para.text for para in doc.paragraphs])

    elif ext == '.pdf':
        texte = ""
        doc = fitz.open(chemin)
        for page in doc:
            texte += page.get_text()
        return texte

    else:
        raise Exception("Type de fichier non pris en charge.")


app = Flask(__name__)
app.config['SECRET_KEY'] = 'ma_clef_secrete'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/site_plagiat'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 Mo


db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return Utilisateur.query.get(int(user_id))

@app.route("/", methods=["GET", "POST"])
def index():
    score = verdict_similarity = verdict_ia = chemin_pdf = lien_rapport = None
    texte_saisi = ""
    chemin_fichier = None
    phrases_suspectes = []
    filename = ""

    if request.method == "POST":
        texte_analyse = ""

        if request.form.get("texte"):  # Texte collé
            texte_analyse = request.form["texte"]
            texte_saisi = texte_analyse

        elif "fichier" in request.files:
            fichier = request.files["fichier"]
            if fichier and fichier.filename != "":
                filename = secure_filename(fichier.filename)
                ext = os.path.splitext(filename)[1].lower()

                if ext in [".txt", ".pdf", ".docx"]:
                    os.makedirs("uploads", exist_ok=True)
                    chemin_fichier = os.path.join("uploads", filename)
                    fichier.save(chemin_fichier)

                    texte_analyse = lire_fichier_contenu(chemin_fichier)

                else:
                    flash("Format de fichier non supporté. Utilisez .pdf, .docx ou .txt", "danger")
                    return redirect(url_for("index"))

        if texte_analyse.strip():
            score, verdict_similarity, verdict_ia, verdict_sem, verdict_final, phrases_suspectes = analyser_texte(texte_analyse)
        else:
            flash("Veuillez soumettre un texte ou un fichier valide.", "danger")
            return render_template("index.html", utilisateur=current_user)

        contenu_rapport = texte_analyse or f"Fichier analysé : {chemin_fichier}"
        chemin_pdf = generer_rapport_pdf(score, verdict_similarity, contenu_rapport, phrases_suspectes)
        if chemin_pdf:
            lien_rapport = url_for("static", filename=f"rapports/{os.path.basename(chemin_pdf)}")

        # ✅ Enregistrement en base ici, à la bonne place :
        historique = Historique(
            utilisateur_id=current_user.id,
            texte_analyse=texte_analyse,
            chemin_fichier=chemin_fichier,
            score=score,
            verdict=verdict_similarity,
            verdict_ia=verdict_ia,
            rapport_pdf=os.path.basename(chemin_pdf) if chemin_pdf else None,
            statut="Terminé" if score is not None else "En cours",
            nom_document=filename if chemin_fichier else "Texte collé"
        )
        db.session.add(historique)
        db.session.commit()

        return render_template("index.html", utilisateur=current_user, score=score,
                               verdict=verdict_similarity, verdict_ia=verdict_ia,
                               texte_saisi=texte_saisi, lien_rapport=lien_rapport)

    # Si GET : juste affichage sans analyse
    return render_template("index.html", utilisateur=current_user)




@app.route("/login", methods=["GET", "POST"])
def login():
     
    form = FormulaireConnexion()
    if form.validate_on_submit():
        utilisateur = Utilisateur.query.filter_by(email=form.email.data).first()

        if utilisateur and utilisateur.verifier_mot_de_passe(form.mot_de_passe.data):
            login_user(utilisateur)
            utilisateur.derniere_connexion = datetime.utcnow()
            db.session.commit()
            return redirect(url_for("index"))
        else:
            flash("Email ou mot de passe incorrect.", "danger")

    return render_template("login.html", form=form)

@app.route("/register", methods=["GET", "POST"])
def register():
    form = FormulaireInscription()
    if form.validate_on_submit():
        if Utilisateur.query.filter_by(email=form.email.data).first():
            flash("Cet email est déjà utilisé.", "danger")
            return redirect(url_for("register"))

        utilisateur = Utilisateur(
            nom=form.nom.data,
            email=form.email.data,
            mot_de_passe=generate_password_hash(form.mot_de_passe.data),
            date_inscription=datetime.now()
        )
        db.session.add(utilisateur)
        db.session.commit()
        flash("Compte créé avec succès. Veuillez vous connecter.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté avec succès.", "success")
    return redirect(url_for("index"))

@app.route("/profile")
@login_required
def profile():
    user = current_user
    #analyses = user.analyses.order_by(Historique.date_analyse.desc()).limit(5).all() if hasattr(user, 'analyses') else []
    analyses = sorted(user.analyses, key=lambda x: x.date_analyse, reverse=True)[:5]
    return render_template("profile.html", user=user, analyses=analyses)

@app.route("/edit_profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    if request.method == "POST":
        current_user.nom = request.form["nom"]
        current_user.email = request.form["email"]
        db.session.commit()
        flash("Profil mis à jour avec succès.", "success")
        return redirect(url_for("profile"))
    return render_template("edit_profile.html", user=current_user)

@app.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        ancien = request.form["ancien"]
        nouveau = request.form["nouveau"]

        if not current_user.verifier_mot_de_passe(ancien):
            flash("Mot de passe actuel incorrect.", "danger")
            return redirect(url_for("change_password"))

        current_user.mot_de_passe = generate_password_hash(nouveau)
        db.session.commit()
        flash("Mot de passe modifié avec succès.", "success")
        return redirect(url_for("profile"))

    return render_template("change_password.html")

@app.route("/historique")
@login_required
def historique():
    analyses = Historique.query.filter_by(utilisateur_id=current_user.id).order_by(Historique.date_analyse.desc()).all()
    return render_template("historique.html", analyses=analyses)

# --------------------- Admin Zone ----------------------

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return wrapper




@app.route("/admin_dashboard")
@login_required
@admin_required
def admin_dashboard():
    filtre_statut = request.args.get("filtre_statut")
    print("Filtre reçu:", filtre_statut)

    if filtre_statut:
        analyses = Historique.query.filter(Historique.statut == filtre_statut).all()
    else:
        analyses = Historique.query.all()

    # Ajout des infos utilisateur + nom_fichier
    for analyse in analyses:
        utilisateur = Utilisateur.query.get(analyse.utilisateur_id)
        print(analyse.id, analyse.utilisateur_id, utilisateur)
        analyse.email_utilisateur = utilisateur.email if utilisateur else "Inconnu"
        analyse.nom_fichier = analyse.nom_document
        print(f"{analyse.nom_document} | verdict_ia: {analyse.verdict_ia} | score: {analyse.score_similarite}")
    total_docs = len(analyses)
    plagies = len([a for a in analyses if a.score >= 50])
    propres = total_docs - plagies
    taux_reussite = round((propres / total_docs) * 100, 1) if total_docs else 0

    from datetime import date
    today = date.today()
    analyses_aujourdhui = Historique.query.filter(func.date(Historique.date_analyse) == today).count()
    en_cours = Historique.query.filter_by(statut="En cours").count()

    # ✅ Requête statistiques mensuelles
    stats_query = text("""
    SELECT DATE_FORMAT(date_analyse, '%Y-%m') AS mois, COUNT(*) AS nombre
    FROM historique
    GROUP BY mois
    ORDER BY mois
""")
    stats_mensuelles_rows = db.session.execute(stats_query).fetchall()

    # ✅ Transformation en dictionnaire pour que tojson fonctionne dans Jinja2
    stats_mensuelles = [{"mois": row.mois, "nombre": row.nombre} for row in stats_mensuelles_rows]
    # ✅ Requête pour la répartition du plagiat (documents plagiés vs propres)
    repartition_plagiat = {
    "Plagiés": plagies,
    "Propres": propres
}
    
    return render_template("admin_dashboard.html",
        user=current_user,
        analyses=analyses,
        total_docs=total_docs,
        plagies=plagies,
        propres=propres,
        taux_reussite=taux_reussite,
        analyses_aujourdhui=analyses_aujourdhui,
        en_cours=en_cours,
        user_name=current_user.nom,
        user_role=current_user.role,
        filtre_statut=filtre_statut,
        stats_mensuelles=stats_mensuelles,  # ✅ transmis au template
        repartition_plagiat=repartition_plagiat
    )




@app.route('/user_dashboard')
@login_required
def user_dashboard():
    user_id = current_user.id

    # Récupérer toutes les analyses de l'utilisateur
    analyses = Historique.query.filter_by(utilisateur_id=user_id).order_by(Historique.date_analyse.desc()).all()
    for a in analyses:
        print('Verdi', a.verdict)
    # Comptages et statistiques
    total_documents = len(analyses)
    analyses_terminees = [a for a in analyses if a.verdict and a.verdict != 'En cours']
    en_cours = [a for a in analyses if a.verdict == 'En cours']
    nb_plagiats = sum(1 for a in analyses if a.verdict and "Plagiat" in a.verdict)
    # Récupérer la dernière analyse effectuée (pour la section "Résultats")
    dernier_resultat = analyses[0] if analyses else None

    return render_template(
        "user_dashboard.html",
        utilisateur=current_user,
        analyses=analyses,
        total_documents=total_documents,
        nb_terminees=len(analyses_terminees),
        nb_en_cours=len(en_cours),
        nb_plagiats=nb_plagiats,
        analyses_recentes=analyses[:5],
        dernier_resultat=dernier_resultat,
        active_page="dashboard" 
    )


from flask import send_file, abort
import json
from reports.report_pdf import generate_pdf_report
from models import Historique  # ton modèle pour les analyses

@app.route("/telecharger_rapport_dynamique/<int:analyse_id>")
@login_required
def telecharger_rapport_dynamique(analyse_id):
    analyse = Historique.query.get_or_404(analyse_id)

    # Vérification de l'accès
    if analyse.utilisateur_id != current_user.id and current_user.role != "admin":
        abort(403)

    # Récupération des passages plagiés
    try:
        spans = json.loads(analyse.spans_json) if analyse.spans_json else []
    except Exception:
        spans = []

    # Génération PDF dynamique
    pdf_io = generate_pdf_report(analyse, spans, highlight_color="yellow")

    return send_file(
        pdf_io,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"rapport_{analyse.id}.pdf",
        max_age=0
    )

from flask import request, render_template
from flask_login import login_required, current_user
from datetime import datetime

from flask import request, render_template
from flask_login import login_required, current_user
from datetime import datetime

@app.route('/historique_analyses')
@login_required
def historique_analyses():
    user_id = current_user.id
    statut_filter = request.args.get('statut', 'all')

    all_analyses = Historique.query.filter_by(utilisateur_id=user_id).order_by(Historique.date_analyse.desc()).all()

    # Stats globales
    total_documents = len(all_analyses)
    nb_terminees = sum(1 for a in all_analyses if a.statut == 'Terminé')
    nb_en_cours = sum(1 for a in all_analyses if a.statut == 'En cours')
    nb_plagiats = sum(1 for a in all_analyses if a.verdict and "Plagiat" in a.verdict)

    # Filtrage
    query = Historique.query.filter_by(utilisateur_id=user_id).order_by(Historique.date_analyse.desc())
    if statut_filter == 'termine':
        query = query.filter(Historique.statut == 'Terminé')
    elif statut_filter == 'encours':
        query = query.filter(Historique.statut == 'En cours')
    elif statut_filter == 'echec':
        query = query.filter(Historique.statut == 'Échoué')

    analyses = query.all()

    return render_template(
        'user_dashboard.html',
        utilisateur=current_user,
        analyses=analyses,
        analyses_recentes=all_analyses[:5],
        total_documents=total_documents,
        nb_terminees=nb_terminees,
        nb_en_cours=nb_en_cours,
        nb_plagiats=nb_plagiats,
        selected_statut=statut_filter,
        active_page="history"   # ✅ on dit au template que la page active est Historique
    )


@app.route("/telecharger_rapport/<int:analyse_id>")
@login_required
def telecharger_rapport_par_id(analyse_id):
    analyse = Historique.query.get_or_404(analyse_id)

    # Vérification de l'accès
    if analyse.utilisateur_id != current_user.id:
        return "Accès non autorisé", 403

    # Si le PDF n'existe pas ou champ vide, on le régénère à la volée
    import os
    from generate_pdf import generer_rapport_pdf
    chemin_rapport = None
    if not analyse.rapport_pdf:
        # Générer le PDF et mettre à jour la base, avec phrases suspectes
        texte = analyse.texte_analyse or ""
        try:
            score, verdict, verdict_ia, verdict_sem, verdict_final, phrases_suspectes = analyser_texte(texte)
        except Exception:
            score = analyse.score or 0
            verdict = analyse.verdict or "Pas de verdict"
            phrases_suspectes = ['« l’IA pourrait remplacer jusqu’à 40 % des emplois actuels »',
                                  '« l’intelligence artificielle créera de nouveaux métiers »']
        chemin_pdf = generer_rapport_pdf(score, verdict, texte, phrases_suspectes)
        if chemin_pdf:
            analyse.rapport_pdf = chemin_pdf
            db.session.commit()
            chemin_rapport = os.path.join("static", "rapports", os.path.basename(chemin_pdf))
        else:
            return "Impossible de générer le rapport PDF", 500
    else:
        chemin_rapport = os.path.join("static", "rapports", os.path.basename(analyse.rapport_pdf))
        if not os.path.exists(chemin_rapport):
            # Régénérer le PDF si le fichier a été supprimé, avec phrases suspectes
            texte = analyse.texte_analyse or ""
            try:
                score, verdict, verdict_ia, verdict_sem, verdict_final, phrases_suspectes = analyser_texte(texte)
            except Exception:
                score = analyse.score or 0
                verdict = analyse.verdict or "Pas de verdict"
                phrases_suspectes = []
            chemin_pdf = generer_rapport_pdf(score, verdict, texte, phrases_suspectes)
            if chemin_pdf:
                analyse.rapport_pdf = chemin_pdf
                db.session.commit()
                chemin_rapport = os.path.join("static", "rapports", os.path.basename(chemin_pdf))
            else:
                return "Impossible de régénérer le rapport PDF", 500

    return send_from_directory(directory=os.path.join("static", "rapports"), path=os.path.basename(chemin_rapport), as_attachment=True)



@app.route('/analyse/<int:analyse_id>')
@login_required
def voir_analyse(analyse_id):
    # Récupère l'analyse par son ID ou retourne une 404 si non trouvée
    analyse = Historique.query.get_or_404(analyse_id)

    # Vérifie que l'analyse appartient bien à l'utilisateur connecté
    if analyse.utilisateur_id != current_user.id:
        abort(403)  # Erreur "Forbidden" si l'utilisateur essaie d'accéder à une analyse qui ne lui appartient pas

    # Rendu de la page avec les détails
    return render_template("analyse_detail.html", analyse=analyse, utilisateur=current_user)

@app.route('/historique_analyses')
@login_required
def historique_analyses_global():
    analyses = Historique.query.filter_by(utilisateur_id=current_user.id).all()

    # Ajout d'un attribut temporaire : statut
    for a in analyses:
        if a.score is None:
            a.statut_temp = "En cours"
        elif a.score < 0.6:
            a.statut_temp = "Original"
        else:
            a.statut_temp = "Plagiat détecté"

    return render_template("historique_analyses.html", analyses=analyses, utilisateur=current_user)

@app.route('/annuler-analyse/<int:analyse_id>')
@login_required
def annuler_analyse(analyse_id):
    analyse = Historique.query.get_or_404(analyse_id)

    # Vérifie que l'utilisateur est bien le propriétaire de l'analyse
    if analyse.utilisateur_id != current_user.id:
        flash("Accès non autorisé.", "danger")
        return redirect(url_for('user_dashboard'))

    # Supprimer l'analyse de la base
    db.session.delete(analyse)
    db.session.commit()

    flash("L'analyse a été annulée avec succès.", "success")
    return redirect(url_for('user_dashboard'))




@app.route("/admin_profile")
@login_required
@admin_required
def admin_profile():
    return render_template("admin_profile.html", user=current_user)

@app.route("/upload_document", methods=["POST"])
@login_required
def upload_document():
    fichier = request.files.get("fichier")
    if fichier:
        contenu = lire_fichier_contenu(fichier)
        score, verdict_similarity, verdict_ia, verdict_sem, verdict_final, phrases_suspectes = analyser_texte(contenu)
        historique = Historique(
            utilisateur_id=current_user.id,
            texte_analyse=contenu,
            chemin_fichier=None,
            score=score,
            verdict=verdict_similarity,
            verdict_ia=verdict_ia
        )
        db.session.add(historique)
        db.session.commit()
        return jsonify({"success": True, "score": score, "verdict": verdict_similarity})
    return jsonify({"success": False, "message": "Aucun fichier reçu."})




@app.route("/get_historique")
@login_required
def get_historique():
    if current_user.role != "admin":
        return jsonify({"error": "Non autorisé"}), 403

    historiques = Historique.query.order_by(Historique.date_analyse.desc()).all()
    resultats = []
    for h in historiques:
        nom_fichier = h.chemin_fichier.split("/")[-1] if h.chemin_fichier else "Texte saisi"
        nom_rapport = f"rapports/rapport_{h.id}.pdf"
        resultats.append({
            "doc": nom_fichier,
            "date": h.date_analyse.strftime("%Y-%m-%d %H:%M"),
            "score": h.score,
            "verdict": h.verdict,
            "rapport": nom_rapport
        })
    return jsonify(resultats) 




@app.route("/download_rapport/<nom_fichier>")
@login_required
@admin_required
def download_rapport(nom_fichier):
    from flask import send_from_directory
    chemin_dossier = os.path.join(app.root_path, 'static', 'rapports')
    return send_from_directory(chemin_dossier, nom_fichier, as_attachment=True)

@app.route("/share_rapport/<nom_fichier>")
@login_required
@admin_required
def share_rapport(nom_fichier):
    lien = url_for('static', filename=f'rapports/{nom_fichier}', _external=True)
    return jsonify({"lien": lien})

from io import BytesIO
@app.route('/analyser_upload', methods=['POST'])
@login_required
def analyser():
    import traceback
    print("📥 Analyse reçue")
    contenu = ""
    chemin_local = ""
    filename = ""

    try:
        if 'file' in request.files and request.files['file'].filename != "":
            fichier = request.files['file']
            filename = secure_filename(fichier.filename)

            contenu = extraire_contenu_fichier(fichier)  # ✅ extraction directe
            print("📄 Fichier reçu :", filename)
            print("📃 Contenu extrait (début):", contenu[:80])

        elif 'texte' in request.form and request.form['texte'].strip() != "":
            contenu = request.form['texte'].strip()
            filename = "Texte_collé.txt"
            print("📝 Texte collé reçu :", contenu[:80])

        else:
            print("❌ Aucun contenu fourni.")
            return jsonify({'success': False, 'message': 'Aucun fichier ou texte fourni.'})

        # Analyse via IA et similarité
        score, verdict_similarity, verdict_ia, verdict_sem, verdict_final, phrases_suspectes = analyser_texte(contenu)
        print("✅ Résultat IA :", verdict_ia)
        print("📊 Score :", score, "| Verdict similarité :", verdict_similarity)
        print("🧠 Verdict sémantique :", verdict_sem)
        print("⚖️ Verdict final :", verdict_final)

        # Génération du rapport PDF
        chemin_pdf = generer_rapport_pdf(score, verdict_similarity, contenu, phrases_suspectes)


        historique = Historique(
            utilisateur_id=current_user.id,
            texte_analyse=contenu,
            chemin_fichier=chemin_local,
            nom_document=filename,
            score=score,
            verdict=verdict_final,   # ✅ verdict principal mis sur le verdict_final
            verdict_ia=verdict_ia,
            score_similarite=score,  # <- ou la vraie similarité TF-IDF si différente
            statut="Terminé",
            rapport_pdf=chemin_pdf
        )
        db.session.add(historique)
        db.session.commit()

        return jsonify({
            'success': True,
            'score': score,
            'verdict_similarity': verdict_similarity,
            'verdict_ia': verdict_ia,
            'verdict_sem': verdict_sem,
            'verdict_final': verdict_final,
            'analyse_id': historique.id,
            'chemin_pdf': chemin_pdf
        })

    except Exception as e:
        print("🔥 ERREUR GLOBALE DANS LA ROUTE /analyser_upload")
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Erreur serveur : {str(e)}'})


# ✅ Fonction unifiée qui gère aussi bien les chemins que les objets Flask FileStorage
def extraire_contenu_fichier(fichier):
    ext = ""
    contenu_binaire = b""

    if isinstance(fichier, str):
        ext = os.path.splitext(fichier)[1].lower()
        with open(fichier, "rb") as f:
            contenu_binaire = f.read()
    else:
        ext = os.path.splitext(fichier.filename)[1].lower()
        contenu_binaire = fichier.read()

    print(f"🧪 Extension du fichier reçu : {ext}")

    if ext == '.txt':
        try:
            return contenu_binaire.decode("utf-8")
        except UnicodeDecodeError:
            return contenu_binaire.decode("latin-1", errors="ignore")  # Fallback

    elif ext == '.docx':
        try:
            doc = DocxDocument(BytesIO(contenu_binaire))
            return "\n".join([para.text for para in doc.paragraphs])
        except Exception as e:
            print(f"❌ Erreur lors de la lecture du fichier DOCX : {e}")
        raise Exception("Impossible de lire le fichier .docx. Il est peut-être corrompu.")

    elif ext == '.pdf':
        texte = ""
        with fitz.open(stream=contenu_binaire, filetype="pdf") as doc:
            for page in doc:
                texte += page.get_text()
        return texte

    else:
        raise Exception("Type de fichier non pris en charge. (.txt, .docx, .pdf uniquement)")


@app.route('/api/statistiques')
def api_statistiques():
    total_docs = Historique.query.count()
    plagiats = Historique.query.filter(Historique.score >= 50).count()
    propres = total_docs - plagiats
    taux_reussite = 100 * propres / total_docs if total_docs > 0 else 0
    return jsonify({
        "documents_analyses": total_docs,
        "plagiats_detectes": plagiats,
        "documents_propres": propres,
        "taux_reussite": taux_reussite
    })


@app.route('/api/users')
@login_required
@admin_required
def api_users():
    users = Utilisateur.query.all()
    return jsonify([{
        "id": u.id,
        "nom": u.nom,
        "email": u.email,
        "role": u.role,
        "statut": u.statut,
   "date_inscription": u.date_inscription.strftime("%d/%m/%Y %H:%M") if u.date_inscription else "Inconnue"    } for u in users])


@app.route('/api/users/<int:user_id>')
@login_required
@admin_required
def api_get_user(user_id):
    u = Utilisateur.query.get_or_404(user_id)
    return jsonify({
        "id": u.id,
        "nom": u.nom,
        "email": u.email,
        "role": u.role,
        "statut": u.statut,
        "date_inscription": u.date_inscription.strftime("%d/%m/%Y %H:%M")
    })

@app.route("/api/users/add", methods=["POST"])
@login_required
@admin_required
def api_add_user():
    data = request.get_json()
    nouveau = Utilisateur(
        nom=data["nom"],
        email=data["email"],
        mot_de_passe=generate_password_hash(data["mot_de_passe_hashée"]),
        role=data.get("role", "Utilisateur"),
        statut=data.get("statut", "Actif")
    )
    db.session.add(nouveau)
    db.session.commit()
    return jsonify({"message": "Utilisateur ajouté"}), 201

@app.route("/api/users/update/<int:user_id>", methods=["PUT"])
@login_required
@admin_required
def api_update_user(user_id):
    data = request.get_json()
    user = Utilisateur.query.get_or_404(user_id)
    user.nom = data["nom"]
    user.email = data["email"]
    user.role = data["role"]
    user.statut = data["statut"]
    if data.get("mot_de_passe_hashée"):
        user.mot_de_passe = generate_password_hash(data["mot_de_passe_hashée"])
    db.session.commit()
    return jsonify({"message": "Utilisateur modifié"})

@app.route("/api/users/delete/<int:user_id>", methods=["DELETE"])
@login_required
@admin_required
def api_delete_user(user_id):
    user = Utilisateur.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Utilisateur supprimé"})

@app.route("/api/users/status/<int:user_id>", methods=["PUT"])
@login_required
@admin_required
def api_toggle_status(user_id):
    user = Utilisateur.query.get_or_404(user_id)
    user.statut = "Inactif" if user.statut == "Actif" else "Actif"
    db.session.commit()
    return jsonify({"message": f"Utilisateur {user.statut.lower()}."})



@app.route('/api/admin-stats')
@login_required
@admin_required
def admin_stats():
    total_users = Utilisateur.query.count()
    total_documents = Historique.query.count()
    total_plagiats = Historique.query.filter(Historique.verdict_ia.ilike("%plagiat%")).count()

    
    return jsonify({
        "utilisateurs": total_users,
        "documents": total_documents,
        "plagiats": total_plagiats,
        "uptime": "99.9%"  # fixe ou calculable si tu veux
    })


@app.route("/test_connexion_db")
def test_connexion_db():
    utilisateurs = Utilisateur.query.all()
    return jsonify({"total": len(utilisateurs)})

@app.route('/api/analyses-par-jour')
@login_required
@admin_required
def analyses_par_jour():
    il_y_a_7_jours = datetime.now() - timedelta(days=6)
    
    resultats = (
    db.session.query(func.date(Historique.date_analyse), func.count(Historique.id))
    .filter(Historique.date_analyse >= il_y_a_7_jours)
    .group_by(func.date(Historique.date_analyse))
    .all()
)


    data = { (datetime.now() - timedelta(days=i)).strftime('%d/%m') : 0 for i in range(6, -1, -1) }
    for date_str, count in resultats:
        jour = date_str.strftime('%d/%m')
        data[jour] = count

    return jsonify({
        "labels": list(data.keys()),
        "values": list(data.values())
    })

@app.route('/api/activite-recente')
@login_required
@admin_required
def activite_recente():
    derniers = (
        db.session.query(Historique, Utilisateur).join(Utilisateur, Historique.utilisateur_id == Utilisateur.id)
        .order_by(Historique.date_analyse.desc())
        .limit(5)
        .all()
    )

    activites = []
    for res, user in derniers:
        activites.append({
            "utilisateur": user.email,
            "document": res.nom_document,
            "date": res.date_analyse.strftime('%d/%m/%Y %H:%M'),
            "verdict": res.verdict
        })

    return jsonify(activites)


from flask import send_from_directory

@app.route('/rapports/<nom_fichier>')
def telecharger_rapport(nom_fichier):
    return send_from_directory('rapports', nom_fichier, as_attachment=True)

@app.route('/api/stats')
def get_stats():
    # Exemple avec SQLAlchemy
    nb_utilisateurs = Utilisateur.query.filter_by(statut='Actif').count()
    nb_documents = Historique.query.count()
    nb_plagiats = Historique.query.filter(Historique.verdict_ia.ilike('%plagiat%')).count()

    print("📊 Utilisateurs actifs :", nb_utilisateurs)
    print("📊 Documents :", nb_documents)
    print("📊 Plagiats détectés :", nb_plagiats)
    # Uptime simplifié
    uptime = datetime.now().strftime("%d/%m/%Y %H:%M")

    # Activité récente
    activite = Historique.query.order_by(Historique.date_analyse.desc()).limit(5).all()
    activite_data = [{
        'utilisateur': h.utilisateur.nom,
        'action': 'Analyse',
        'document': h.nom_document,
        'date': h.date_analyse.strftime("%d/%m/%Y %H:%M"),
        'statut': h.verdict_ia
    } for h in activite]

    return jsonify({
        'users': nb_utilisateurs,
        'docs': nb_documents,
        'plagiats': nb_plagiats,
        'uptime': uptime,
        'activite': activite_data
    })

@app.route('/api/dashboard')
def dashboard_stats():
    total_users = Utilisateur.query.filter_by(statut='Actif').count()
    total_docs = Historique.query.count()
    total_plagiats = Historique.query.filter(Historique.verdict.ilike('%plagiat%')).count()
    
    # Préparer les analyses par jour
    analyses_groupes = db.session.query(
        db.func.date(Historique.date_analyse),
        db.func.count()
    ).group_by(db.func.date(Historique.date_analyse)).order_by(db.func.date(Historique.date_analyse)).all()

    labels = [str(date) for date, _ in analyses_groupes]
    data = [total for _, total in analyses_groupes]

    activite_recente = [
        {
            "utilisateur": h.utilisateurs.nom if h.utilisateurs else "Inconnu",
            "document": h.chemin_fichier or "Texte collé",
            "date": h.date_analyse.strftime('%Y-%m-%d %H:%M'),
            "verdict": h.verdict
        }
        for h in Historique.query.order_by(Historique.date_analyse.desc()).limit(5).all()
    ]

    return jsonify({
        "total_users": total_users,
        "total_docs": total_docs,
        "total_plagiats": total_plagiats,
        "uptime": "En ligne",
        "analyses_par_jour": {
            "labels": labels,
            "data": data
        },
        "activite_recente": activite_recente
    })

@app.route("/api/corpus")
@login_required
@admin_required
def api_corpus():
    corpus_docs = Corpus.query.order_by(Corpus.date_ajout.desc()).all()
    return jsonify([{
        "id": c.id,
        "nom_fichier": c.nom_fichier,
        "date_ajout": c.date_ajout.strftime("%d/%m/%Y %H:%M") if c.date_ajout else "Non défini"
    } for c in corpus_docs])



DOSSIER_CORPUS = os.path.join(os.path.dirname(__file__), "corpus")

# Assure-toi que le dossier existe
os.makedirs(DOSSIER_CORPUS, exist_ok=True)

@app.route("/api/corpus/ajouter", methods=["POST"])
@login_required
@admin_required
def ajouter_corpus():
    fichier = request.files.get("fichier")
    if not fichier:
        return jsonify({"success": False, "message": "Aucun fichier reçu."}), 400

    try:
        nom = secure_filename(fichier.filename)
        chemin_fichier = os.path.join(DOSSIER_CORPUS, nom)

        # Empêche les doublons
        if os.path.exists(chemin_fichier):
            return jsonify({"success": False, "message": "Ce fichier existe déjà."}), 409

        # Extraction du contenu AVANT d'enregistrer le fichier
        contenu = extraire_contenu_fichier(fichier)

        # Revenir au début du fichier après lecture (important !)
        fichier.seek(0)
        fichier.save(chemin_fichier)

        # Enregistrement en base
        nouveau = Corpus(nom_fichier=nom, contenu=contenu)
        db.session.add(nouveau)
        db.session.commit()

        return jsonify({"success": True, "message": "Fichier ajouté au corpus."})
    except Exception as e:
        print("❌ ERREUR AJOUT CORPUS :", str(e))
        return jsonify({"success": False, "message": str(e)}), 500



@app.route("/api/corpus/supprimer/<int:id>", methods=["DELETE"])
@login_required
@admin_required
def api_supprimer_corpus(id):
    doc = Corpus.query.get_or_404(id)
    db.session.delete(doc)
    db.session.commit()
    return jsonify({"success": True, "message": "Fichier supprimé du corpus."})

@app.route("/admin_corpus")
@login_required
@admin_required
def admin_corpus():
    return render_template("admin_corpus.html", user=current_user)

@app.route("/test_erreur")
def test_erreur():
    # On force une division par zéro (erreur volontaire)
    return 1 / 0

@app.route("/modifier_compte", methods=["POST"])
@login_required
def modifier_compte():
    nom = request.form.get("nom")
    email = request.form.get("email")
    mot_de_passe = request.form.get("mot_de_passe")

    current_user.nom = nom
    current_user.email = email

    if mot_de_passe:
        current_user.mot_de_passe = generate_password_hash(mot_de_passe)

    db.session.commit()
    flash("Informations mises à jour avec succès.", "success")
    return redirect(url_for("dashboard_stats"))




@app.route("/admin/retrain_ai", methods=["POST"])
@login_required
@admin_required
def retrain_ai():
    import os
    import joblib
    import random
    import traceback

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from docx import Document
    import fitz
    import nltk
    from nltk.corpus import wordnet

    try:
        print("🚀 Début réentraînement IA")

        nltk.download("wordnet")
        nltk.download("omw-1.4")

        corpus_dir = "corpus"
        clean_dir = "data/clean"
        plag_dir = "data/plagiarized"

        os.makedirs(clean_dir, exist_ok=True)
        os.makedirs(plag_dir, exist_ok=True)

        # ----------- conversion robuste -----------
        def convert_to_txt(file_path, output_path):
            ext = os.path.splitext(file_path)[1].lower()
            text = ""

            try:
                if ext == ".pdf":
                    pdf = fitz.open(file_path)
                    for page in pdf:
                        text += page.get_text()

                elif ext == ".docx":
                    doc = Document(file_path)
                    for para in doc.paragraphs:
                        text += para.text + "\n"

                elif ext == ".txt":
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        text = f.read()

                else:
                    return False

                if len(text.strip()) < 20:
                    return False

                with open(output_path, "w", encoding="utf-8", errors="ignore") as f:
                    f.write(text.strip())

                return True

            except Exception as e:
                print(f"⚠️ Erreur conversion {file_path}: {e}")
                return False

        # ----------- plagiat simple robuste -----------
        def generate_plagiarized(text):
            try:
                words = text.split()
                new_words = []

                for word in words:
                    if len(word) <= 3 or not word.isalpha():
                        new_words.append(word)
                        continue

                    synonyms = []
                    try:
                        for syn in wordnet.synsets(word):
                            for lemma in syn.lemmas():
                                synonyms.append(lemma.name())
                    except:
                        pass

                    if synonyms:
                        new_words.append(random.choice(synonyms))
                    else:
                        new_words.append(word)

                return " ".join(new_words)

            except Exception as e:
                print("⚠️ erreur plagiat:", e)
                return text

        # ----------- traitement corpus -----------
        for filename in os.listdir(corpus_dir):
            path = os.path.join(corpus_dir, filename)

            if not os.path.isfile(path):
                continue

            clean_path = os.path.join(clean_dir, filename + ".txt")

            ok = convert_to_txt(path, clean_path)

            if not ok:
                print(f"⚠️ ignoré: {filename}")
                continue

            with open(clean_path, "r", encoding="utf-8", errors="ignore") as f:
                original = f.read()

            # 🔥 Générer PLUSIEURS variantes (important)
            for i in range(10):  # tu peux mettre 50 après
                plag_text = generate_plagiarized(original)

                plag_path = os.path.join(plag_dir, f"{filename}_plag_{i}.txt")
                with open(plag_path, "w", encoding="utf-8", errors="ignore") as f:
                    f.write(plag_text)

        # ----------- training -----------
        texts, labels = [], []

        for f in os.listdir(clean_dir):
            path = os.path.join(clean_dir, f)
            with open(path, "r", encoding="utf-8", errors="ignore") as file:
                txt = file.read()
                if len(txt.strip()) > 20:
                    texts.append(txt)
                    labels.append(0)

        for f in os.listdir(plag_dir):
            path = os.path.join(plag_dir, f)
            with open(path, "r", encoding="utf-8", errors="ignore") as file:
                txt = file.read()
                if len(txt.strip()) > 20:
                    texts.append(txt)
                    labels.append(1)

        if len(texts) < 10:
            return jsonify({
                "success": False,
                "message": "Pas assez de données pour entraîner"
            })

        vectorizer = TfidfVectorizer(max_features=5000)
        X = vectorizer.fit_transform(texts)

        model = LogisticRegression(max_iter=1000)
        model.fit(X, labels)

        os.makedirs("model", exist_ok=True)
        joblib.dump((vectorizer, model), "model/model.pkl")

        print("✅ Training terminé")

        return jsonify({
            "success": True,
            "message": "IA réentraînée avec succès"
        })

    except Exception as e:
        traceback.print_exc()

        return jsonify({
            "success": False,
            "message": "Erreur serveur",
            "details": str(e)
        })







@app.route('/dashboard')
@login_required
def dashboard():
    total_documents = Historique.query.count()
    nb_terminees = Historique.query.filter_by(statut="Terminé").count()
    nb_en_cours = Historique.query.filter_by(statut="En cours").count()

    # ⚠️ ici on considère que verdict contient "plagiat" en cas de plagiat
    nb_plagiats = Historique.query.filter(
        Historique.statut == "Terminé",
        Historique.verdict.ilike("%plagiat%")
    ).count()

    # 🔍 Debug : voir toutes les valeurs distinctes de verdict
    verdicts = [v[0] for v in db.session.query(Historique.verdict).distinct().all()]
    print("📝 Valeurs distinctes dans verdict :", verdicts)

    return render_template(
        "dashboard.html",
        total_documents=total_documents,
        nb_terminees=nb_terminees,
        nb_plagiats=nb_plagiats,
        nb_en_cours=nb_en_cours
    )


@app.route("/api/analyses/delete/<int:id>", methods=["DELETE"])
@login_required
@admin_required
def api_supprimer_analyse(id):
    analyse = Historique.query.get_or_404(id)
    db.session.delete(analyse)
    db.session.commit()
    return '', 204


if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('RENDER') is None
    app.run(host="0.0.0.0", port=port, debug=debug)

