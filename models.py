from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import check_password_hash

db = SQLAlchemy()

class Utilisateur(UserMixin, db.Model):
    __tablename__ = "utilisateurs"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(200), nullable=False)
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)  # 🔸 Nouvel attribut admin
    role = db.Column(db.String(50), default="utilisateurs")  # 👈 AJOUT ICI
    derniere_connexion = db.Column(db.DateTime)
    statut = db.Column(db.String(20), default='Actif')

    # Relation avec l'historique
    historiques = db.relationship("Historique", backref="utilisateurs", lazy=True)

    def verifier_mot_de_passe(self, mot_de_passe_en_clair):
        return check_password_hash(self.mot_de_passe, mot_de_passe_en_clair)
    @property
    def is_admin_user(self):
        return self.role == 'admin'
      

from sqlalchemy.dialects.mysql import JSON
class Historique(db.Model):
    __tablename__ = 'historique'
    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateurs.id'))
    nom_document = db.Column(db.String(100))
    texte_analyse = db.Column(db.Text)
    chemin_fichier = db.Column(db.String(255))
    score = db.Column(db.Float)
    verdict = db.Column(db.String(255))           # verdict_similarity
    verdict_ia = db.Column(db.String(255))        # ✅ Ajouté
    date_analyse = db.Column(db.DateTime, default=datetime.utcnow)
    rapport_pdf = db.Column(db.String(255))
    statut = db.Column(db.String(50), default="En cours")
    score_similarite = db.Column(db.Float, nullable=True)

    # ✅ Nouveau champ pour stocker les passages suspects (liste de phrases)
    spans_json = db.Column(db.Text, nullable=True)

    # Relation avec utilisateur
    utilisateur = db.relationship("Utilisateur", backref="analyses")


 # class Analyse(db.Model):
     # id = db.Column(db.Integer, primary_key=True)
     # nom_document = db.Column(db.String(200))
     # score = db.Column(db.Float)
    #  date_analyse = db.Column(db.DateTime)
     # lien_pdf = db.Column(db.String(255))
     # utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateurs.id'))
     # texte_analyse = db.Column(db.Text, nullable=True)
     # fichier_analyse = db.Column(db.String(200), nullable=True)



class Document(db.Model):
    __tablename__ = 'document'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False)
    contenu = db.Column(db.Text, nullable=True)
    taille = db.Column(db.Integer, nullable=True)
    type = db.Column(db.String(100), nullable=True)
    chemin_fichier = db.Column(db.String(300), nullable=True)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateurs.id'), nullable=False)

    utilisateur = db.relationship('Utilisateur', backref='documents')

class Corpus(db.Model):
    __tablename__ = 'corpus'

    id = db.Column(db.Integer, primary_key=True)
    nom_fichier = db.Column(db.String(255), nullable=False)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    contenu = db.Column(db.Text().with_variant(db.Text(length=4294967295), 'mysql'))  # LONGTEXT

