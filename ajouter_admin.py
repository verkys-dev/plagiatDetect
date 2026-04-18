from app import app, db
from models import Utilisateur
from werkzeug.security import generate_password_hash

with app.app_context():
    admin_existe = Utilisateur.query.filter_by(email="admin@plagiat.com").first()
    if not admin_existe:
        admin = Utilisateur(
            nom="Admin",
            email="admin@plagiat.com",
            mot_de_passe=generate_password_hash("admin123"),
            admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Administrateur créé avec succès.")
    else:
        print("⚠️ L'administrateur existe déjà.")
