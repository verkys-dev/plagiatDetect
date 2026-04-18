from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required

from models import db, Utilisateur
from forms import FormulaireInscription, FormulaireConnexion

auth = Blueprint("auth", __name__)

@auth.route("/login", methods=["GET", "POST"])
def login():
    form = FormulaireConnexion()
    if form.validate_on_submit():
        utilisateur = Utilisateur.query.filter_by(email=form.email.data).first()
        if utilisateur and check_password_hash(utilisateur.mot_de_passe, form.mot_de_passe.data):
            login_user(utilisateur)
            flash("✅ Connexion réussie.", "success")
            return redirect(url_for("index"))
        else:
            flash("❌ Email ou mot de passe incorrect.", "danger")
    return render_template("login.html", form=form)

@auth.route("/register", methods=["GET", "POST"])
def register():
    form = FormulaireInscription()
    if form.validate_on_submit():
        # Vérifier si l'email existe déjà
        utilisateur_existant = Utilisateur.query.filter_by(email=form.email.data).first()
        if utilisateur_existant:
            flash("⚠️ Un compte avec cet email existe déjà.", "warning")
            return redirect(url_for("auth.register"))
        
        mot_de_passe_hash = generate_password_hash(form.mot_de_passe.data)
        utilisateur = Utilisateur(
            nom=form.nom.data,
            email=form.email.data,
            mot_de_passe=mot_de_passe_hash,
            admin=False  # utilisateur normal
        )
        db.session.add(utilisateur)
        db.session.commit()
        flash("✅ Inscription réussie. Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html", form=form)

@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("🔒 Déconnexion réussie.", "info")
    return redirect(url_for("auth.login"))

from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required

from models import db, Utilisateur
from forms import FormulaireInscription, FormulaireConnexion

auth = Blueprint("auth", __name__)

# Page d'inscription
@auth.route("/register", methods=["GET", "POST"])
def register():
    form = FormulaireInscription()
    if form.validate_on_submit():
        email_existe = Utilisateur.query.filter_by(email=form.email.data).first()
        if email_existe:
            flash("Un compte avec cet email existe déjà.", "danger")
            return redirect(url_for("auth.register"))
        
        hashed_pwd = generate_password_hash(form.mot_de_passe.data)
        nouvel_utilisateur = Utilisateur(
            nom=form.nom.data,
            email=form.email.data,
            mot_de_passe=hashed_pwd
        )
        db.session.add(nouvel_utilisateur)
        db.session.commit()
        flash("Inscription réussie. Connectez-vous maintenant.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", form=form)

# Page de connexion
@auth.route("/login", methods=["GET", "POST"])
def login():
    form = FormulaireConnexion()
    if form.validate_on_submit():
        utilisateur = Utilisateur.query.filter_by(email=form.email.data).first()
        if utilisateur and check_password_hash(utilisateur.mot_de_passe, form.mot_de_passe.data):
            login_user(utilisateur)
            flash("Connexion réussie.", "success")
            return redirect(url_for("index"))
        else:
            flash("Identifiants incorrects.", "danger")
    return render_template("login.html", form=form)

# Déconnexion
@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Déconnecté avec succès.", "info")
    return redirect(url_for("auth.login"))
