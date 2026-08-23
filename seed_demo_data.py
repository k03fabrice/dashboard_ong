# -*- coding: utf-8 -*-
"""
Génère un jeu de données de démonstration réaliste (12 sites, plusieurs
périodes) pour permettre de tester et présenter le dashboard immédiatement,
avant même la connexion à de vrais formulaires KoBoToolbox.

Exécution : python seed_demo_data.py
"""

import random
from datetime import date, timedelta

from app import create_app
from models import db, Site, Finance, Activite, Formation, Acquis

random.seed(42)

PROVINCES = ["Gitega", "Ngozi", "Muyinga", "Bururi", "Kayanza", "Ruyigi"]
TYPES_SITE = ["École primaire", "École secondaire", "Centre communautaire", "Centre de santé"]
CATEGORIES_FINANCE = ["Formation", "Logistique", "Matériel pédagogique", "Sensibilisation", "Suivi-évaluation", "Administration"]
TYPES_ACTIVITE = ["Sensibilisation communautaire", "Visite à domicile", "Distribution de kits", "Réunion des parents", "Suivi psychosocial"]
THEMES_FORMATION = [
    "Droits de l'enfant",
    "Protection contre les violences",
    "Pratiques parentales positives",
    "Hygiène et santé infantile",
    "Prévention du travail des enfants",
]
INDICATEURS_ACQUIS = [
    "Connaissance des droits de l'enfant",
    "Reconnaissance des signes de maltraitance",
    "Pratiques de discipline positive",
    "Connaissance des services de protection disponibles",
]

NOMS_SITES = [
    "Muramba", "Nyabikenke", "Rutegama", "Bugendana", "Buhoro", "Kizanye",
    "Mutumba", "Nyarusange", "Gishubi", "Rusagara", "Mugera", "Nyabiraba",
    "Rubuye", "Kigwena",
]


def generer_periodes():
    return [f"2025-Q{q}" for q in range(1, 5)] + [f"2026-Q{q}" for q in range(1, 3)]


def peupler():
    app = create_app()
    with app.app_context():
        if Site.query.first():
            print("Des données existent déjà — annulation (supprimez data/suivi_evaluation.db pour régénérer).")
            return

        sites = []
        for nom in NOMS_SITES:
            site = Site(
                nom=nom,
                province=random.choice(PROVINCES),
                commune=f"Commune de {nom}",
                type_site=random.choice(TYPES_SITE),
                responsable=random.choice(["J. Nduwimana", "C. Niyonkuru", "A. Nzeyimana", "F. Bigirimana"]),
            )
            db.session.add(site)
            sites.append(site)
        db.session.flush()

        periodes = generer_periodes()

        # --- Finances ---
        for site in sites:
            for periode in periodes:
                for categorie in random.sample(CATEGORIES_FINANCE, k=3):
                    prevu = random.uniform(800_000, 5_000_000)
                    taux = random.uniform(0.55, 1.08)
                    db.session.add(Finance(
                        site_id=site.id,
                        categorie=categorie,
                        periode=periode,
                        date_enregistrement=date.today() - timedelta(days=random.randint(1, 500)),
                        montant_prevu=round(prevu, 0),
                        montant_realise=round(prevu * taux, 0),
                        devise="BIF",
                        justificatif_disponible=random.random() > 0.12,
                    ))

        # --- Activités ---
        for site in sites:
            for _ in range(random.randint(6, 14)):
                date_prevue = date.today() - timedelta(days=random.randint(1, 400))
                statut = random.choices(
                    ["Réalisée", "Planifiée", "Retardée", "Annulée"],
                    weights=[0.68, 0.12, 0.15, 0.05],
                )[0]
                realisee = statut == "Réalisée"
                prevu_benef = random.randint(20, 150)
                db.session.add(Activite(
                    site_id=site.id,
                    nom_activite=f"{random.choice(TYPES_ACTIVITE)} — {site.nom}",
                    type_activite=random.choice(TYPES_ACTIVITE),
                    date_prevue=date_prevue,
                    date_realisation=date_prevue + timedelta(days=random.randint(0, 5)) if realisee else None,
                    statut=statut,
                    nombre_beneficiaires_prevu=prevu_benef,
                    nombre_beneficiaires_touches=int(prevu_benef * random.uniform(0.5, 1.05)) if realisee else 0,
                    observations="",
                ))

        # --- Formations ---
        formations_par_site = {}
        for site in sites:
            formations_par_site[site.id] = []
            for _ in range(random.randint(2, 5)):
                attendus = random.randint(25, 80)
                garcons = int(attendus * random.uniform(0.4, 0.55) * random.uniform(0.85, 1.0))
                filles = int(attendus * random.uniform(0.45, 0.6) * random.uniform(0.85, 1.0))
                f = Formation(
                    site_id=site.id,
                    theme=random.choice(THEMES_FORMATION),
                    date_session=date.today() - timedelta(days=random.randint(1, 400)),
                    formateur=random.choice(["Équipe FVS-AMADE", "Partenaire local", "Point focal communautaire"]),
                    duree_heures=random.choice([2, 3, 4, 6]),
                    participants_garcons=garcons,
                    participants_filles=filles,
                    participants_attendus=attendus,
                )
                db.session.add(f)
                db.session.flush()
                formations_par_site[site.id].append(f)

        # --- Acquis ---
        for site in sites:
            for f in formations_par_site[site.id]:
                pre = random.uniform(30, 55)
                gain = random.uniform(15, 40)
                db.session.add(Acquis(
                    site_id=site.id,
                    formation_id=f.id,
                    indicateur=random.choice(INDICATEURS_ACQUIS),
                    date_evaluation=f.date_session + timedelta(days=1),
                    score_pre_test=round(pre, 1),
                    score_post_test=round(min(pre + gain, 98), 1),
                    nombre_evalues=f.total_participants,
                ))

        db.session.commit()
        print(f"✅ Données de démonstration créées : {len(sites)} sites, "
              f"{Finance.query.count()} lignes financières, "
              f"{Activite.query.count()} activités, "
              f"{Formation.query.count()} formations, "
              f"{Acquis.query.count()} mesures d'acquis.")


if __name__ == "__main__":
    peupler()
