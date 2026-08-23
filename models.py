# -*- coding: utf-8 -*-
"""
Modèles de données du système de suivi-évaluation.

Un "Site" représente une zone d'intervention (école, colline, commune...).
Les quatre autres modèles couvrent chacun des quatre volets du dashboard :
finances, activités terrain, formations, acquis des bénéficiaires.
"""

from datetime import date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Site(db.Model):
    __tablename__ = "sites"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False, unique=True)
    province = db.Column(db.String(80))
    commune = db.Column(db.String(80))
    type_site = db.Column(db.String(60))  # ex: École, Centre communautaire...
    responsable = db.Column(db.String(120))

    finances = db.relationship("Finance", backref="site", lazy=True)
    activites = db.relationship("Activite", backref="site", lazy=True)
    formations = db.relationship("Formation", backref="site", lazy=True)
    acquis = db.relationship("Acquis", backref="site", lazy=True)

    def __repr__(self):
        return f"<Site {self.nom}>"


class Finance(db.Model):
    """Suivi budgétaire par site, catégorie et période."""
    __tablename__ = "finances"

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    categorie = db.Column(db.String(80), nullable=False)  # ex: Formation, Logistique, Matériel...
    periode = db.Column(db.String(20), nullable=False)  # ex: "2026-Q2"
    date_enregistrement = db.Column(db.Date, default=date.today)
    montant_prevu = db.Column(db.Float, nullable=False, default=0.0)
    montant_realise = db.Column(db.Float, nullable=False, default=0.0)
    devise = db.Column(db.String(10), default="BIF")
    justificatif_disponible = db.Column(db.Boolean, default=True)

    @property
    def taux_execution(self):
        if not self.montant_prevu:
            return 0
        return round((self.montant_realise / self.montant_prevu) * 100, 1)

    @property
    def ecart(self):
        return self.montant_realise - self.montant_prevu


class Activite(db.Model):
    """Activités planifiées et réalisées sur le terrain."""
    __tablename__ = "activites"

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    nom_activite = db.Column(db.String(160), nullable=False)
    type_activite = db.Column(db.String(80))  # ex: Sensibilisation, Distribution, Suivi ménage...
    date_prevue = db.Column(db.Date, nullable=False)
    date_realisation = db.Column(db.Date, nullable=True)
    statut = db.Column(db.String(30), default="Planifiée")  # Planifiée / Réalisée / Retardée / Annulée
    nombre_beneficiaires_prevu = db.Column(db.Integer, default=0)
    nombre_beneficiaires_touches = db.Column(db.Integer, default=0)
    observations = db.Column(db.Text)

    @property
    def taux_realisation(self):
        if not self.nombre_beneficiaires_prevu:
            return 0
        return round((self.nombre_beneficiaires_touches / self.nombre_beneficiaires_prevu) * 100, 1)


class Formation(db.Model):
    """Sessions de formation destinées aux bénéficiaires."""
    __tablename__ = "formations"

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    theme = db.Column(db.String(160), nullable=False)
    date_session = db.Column(db.Date, nullable=False)
    formateur = db.Column(db.String(120))
    duree_heures = db.Column(db.Float, default=0.0)
    participants_garcons = db.Column(db.Integer, default=0)
    participants_filles = db.Column(db.Integer, default=0)
    participants_attendus = db.Column(db.Integer, default=0)

    acquis = db.relationship("Acquis", backref="formation", lazy=True)

    @property
    def total_participants(self):
        return (self.participants_garcons or 0) + (self.participants_filles or 0)

    @property
    def taux_participation(self):
        if not self.participants_attendus:
            return 0
        return round((self.total_participants / self.participants_attendus) * 100, 1)


class Acquis(db.Model):
    """Mesure des acquis (connaissances/compétences) des bénéficiaires,
    généralement via un test avant/après formation."""
    __tablename__ = "acquis"

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("sites.id"), nullable=False)
    formation_id = db.Column(db.Integer, db.ForeignKey("formations.id"), nullable=True)
    indicateur = db.Column(db.String(160), nullable=False)  # ex: "Connaissance des droits de l'enfant"
    date_evaluation = db.Column(db.Date, nullable=False)
    score_pre_test = db.Column(db.Float)  # sur 100
    score_post_test = db.Column(db.Float)  # sur 100
    nombre_evalues = db.Column(db.Integer, default=0)

    @property
    def progression(self):
        if self.score_pre_test is None or self.score_post_test is None:
            return None
        return round(self.score_post_test - self.score_pre_test, 1)


def init_db(app):
    """Initialise la base de données et crée les tables si nécessaire."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
