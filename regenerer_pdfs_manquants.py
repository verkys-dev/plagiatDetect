from app import app, db
from models import Historique
from generate_pdf import generer_rapport_pdf
from flask_login import login_user

with app.app_context():
    analyses = Historique.query.filter((Historique.rapport_pdf == None) | (Historique.rapport_pdf == '')).all()
    print(f"Analyses sans PDF : {len(analyses)}")
    for analyse in analyses:
        print(f"Régénération analyse ID {analyse.id}...")
        # On utilise le texte et le verdict stockés
        score = analyse.score or 0
        verdict = analyse.verdict or "Pas de verdict"
        texte = analyse.texte_analyse or ""
        # Pour compatibilité, pas de phrases_suspectes historiques
        chemin_pdf = generer_rapport_pdf(score, verdict, texte, [])
        if chemin_pdf:
            analyse.rapport_pdf = chemin_pdf
            print(f"  -> PDF généré : {chemin_pdf}")
        else:
            print(f"  !! Erreur lors de la génération du PDF pour l'analyse {analyse.id}")
    db.session.commit()
    print("Terminé.")
