# -*- coding: utf-8 -*-
"""
Configuration centrale du Dashboard de Suivi-Évaluation.
Toutes les valeurs sensibles (jeton API KoBoToolbox, etc.) sont lues depuis
des variables d'environnement pour ne jamais être codées en dur dans le code.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # --- Application Flask ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-moi-en-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

    # --- Base de données locale (SQLite) ---
    DATABASE_PATH = os.path.join(BASE_DIR, "data", "suivi_evaluation.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- KoBoToolbox ---
    # Le "server" varie selon l'organisation : kf.kobotoolbox.org (global) ou
    # eu.kobotoolbox.org (Europe). À adapter selon le compte utilisé.
    KOBO_SERVER = os.environ.get("KOBO_SERVER", "https://kf.kobotoolbox.org")
    KOBO_TOKEN = os.environ.get("KOBO_TOKEN", "")  # jeton API personnel KoBo

    # UID (identifiant) de chaque formulaire KoBo correspondant à un module.
    # À remplacer par les vrais UID une fois les formulaires créés sur KoBo.
    # (Formulaire > Paramètres du projet > "asset_uid" dans l'URL)
    KOBO_ASSETS = {
        "finances": os.environ.get("KOBO_ASSET_FINANCES", ""),
        "activites": os.environ.get("KOBO_ASSET_ACTIVITES", ""),
        "formations": os.environ.get("KOBO_ASSET_FORMATIONS", ""),
        "acquis": os.environ.get("KOBO_ASSET_ACQUIS", ""),
    }

    # Si aucun jeton/asset n'est configuré, l'application fonctionne avec des
    # données de démonstration générées localement (voir seed_demo_data.py).
    USE_DEMO_DATA = os.environ.get("USE_DEMO_DATA", "1") == "1"
