from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/site_plagiat'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Utilisateur(db.Model):
    __tablename__ = 'utilisateur'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    email = db.Column(db.String(100))
    role = db.Column(db.String(20))
    statut = db.Column(db.String(20))
    date_inscription = db.Column(db.DateTime)

@app.route('/test')
def test_connexion():
    try:
        utilisateurs = Utilisateur.query.all()
        return jsonify({
            "total": len(utilisateurs),
            "liste": [
                {
                    "id": u.id,
                    "nom": u.nom,
                    "email": u.email,
                    "role": u.role,
                    "statut": u.statut,
                    "date_inscription": u.date_inscription.strftime("%d/%m/%Y %H:%M") if u.date_inscription else ""
                } for u in utilisateurs
            ]
        })
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
