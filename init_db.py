from flask import Flask
from werkzeug.security import generate_password_hash
from models import db, Utilisateur

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ma_base.db'  # 👉 adapte si c’est PostgreSQL/MySQL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def creer_admin_initial():
    with app.app_context():
        db.create_all()  # Crée les tables si elles n’existent pas encore

        email_admin = "admin@plagiat.com"
        mot_de_passe = "admin123"  # 🔒 Change après le test

        admin_existant = Utilisateur.query.filter_by(email=email_admin).first()
        if not admin_existant:
            admin = Utilisateur(
                nom="Administrateur",
                email=email_admin,
                mot_de_passe=generate_password_hash(mot_de_passe),
                role="admin"  # 👈 si tu as un champ `role` dans ton modèle
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin inséré avec succès.")
        else:
            print("ℹ️ Admin déjà présent.")

if __name__ == "__main__":
    creer_admin_initial()
