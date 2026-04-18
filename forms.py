from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class FormulaireConnexion(FlaskForm):
    email = StringField("Adresse Email", validators=[DataRequired(), Email(), Length(max=100)])
    mot_de_passe = PasswordField("Mot de passe", validators=[DataRequired()])
    submit = SubmitField("Connexion")


class FormulaireInscription(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    mot_de_passe = PasswordField('Mot de passe', validators=[DataRequired()])
    confirmer_mot_de_passe = PasswordField('Confirmer le mot de passe', validators=[
        DataRequired(), EqualTo('mot_de_passe', message='Les mots de passe doivent correspondre')
    ])
    submit = SubmitField("S'inscrire")