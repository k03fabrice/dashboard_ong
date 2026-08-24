# -*- coding: utf-8 -*-
"""
Configuration centrale du Dashboard de Suivi-Évaluation.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # --- Application Flask ---
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-moi-en-production"
    )

    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

    # ==========================================================
    # BASE DE DONNÉES
    # ==========================================================

    # Si DATABASE_URL est fournie (ex: PostgreSQL sur Render),
    # elle est utilisée en priorité.
    DATABASE_URL = os.environ.get("DATABASE_URL")

    if DATABASE_URL:
        # Certaines plateformes utilisent postgres://
        # alors que SQLAlchemy attend postgresql://
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace(
                "postgres://",
                "postgresql://",
                1
            )

        SQLALCHEMY_DATABASE_URI = DATABASE_URL

    else:
        # En local : utiliser le dossier data/
        # Sur Render : utiliser /tmp pour éviter l'erreur
        if os.environ.get("RENDER"):
            DATABASE_DIR = "/tmp/dashboard_ong"
        else:
            DATABASE_DIR = os.path.join(BASE_DIR, "data")

        # Créer automatiquement le dossier
        os.makedirs(DATABASE_DIR, exist_ok=True)

        DATABASE_PATH = os.path.join(
            DATABASE_DIR,
            "suivi_evaluation.db"
        )

        SQLALCHEMY_DATABASE_URI = (
            f"sqlite:///{DATABASE_PATH}"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ==========================================================
    # KOBO TOOLBOX
    # ==========================================================

    KOBO_SERVER = os.environ.get(
        "KOBO_SERVER",
        "https://kf.kobotoolbox.org"
    )

    KOBO_TOKEN = os.environ.get(
        "KOBO_TOKEN",
        ""
    )

    KOBO_ASSETS = {
        "finances": os.environ.get(
            "KOBO_ASSET_FINANCES",
            ""
        ),
        "activites": os.environ.get(
            "KOBO_ASSET_ACTIVITES",
            ""
        ),
        "formations": os.environ.get(
            "KOBO_ASSET_FORMATIONS",
            ""
        ),
        "acquis": os.environ.get(
            "KOBO_ASSET_ACQUIS",
            ""
        ),
    }

    # ==========================================================
    # DONNÉES DE DÉMONSTRATION
    # ==========================================================

    USE_DEMO_DATA = (
        os.environ.get("USE_DEMO_DATA", "1") == "1"
    )