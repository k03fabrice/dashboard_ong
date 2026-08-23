# -*- coding: utf-8 -*-
"""
Synchronisation des données depuis KoBoToolbox vers la base locale.

Comment ça marche
-----------------
1. Chaque module (finances, activités, formations, acquis) correspond à un
   formulaire KoBo distinct, identifié par son "asset UID".
2. On interroge l'API REST de KoBo (endpoint /api/v2/assets/{uid}/data.json)
   avec le jeton personnel (Account Settings > jeton API dans KoBoToolbox).
3. Chaque soumission JSON est transformée en ligne dans la base locale via
   les fonctions `mapper_*`.

IMPORTANT : les noms de champs ci-dessous (ex. "nom_site", "montant_prevu")
sont des exemples. Vous devez les remplacer par les noms EXACTS des
questions de vos formulaires KoBo (visibles dans le générateur de
formulaire, colonne "Name"/"XML name").
"""

import requests
from datetime import datetime

from config import Config
from models import db, Site, Finance, Activite, Formation, Acquis


def _get_or_create_site(nom_site, **kwargs):
    site = Site.query.filter_by(nom=nom_site).first()
    if not site:
        site = Site(nom=nom_site, **kwargs)
        db.session.add(site)
        db.session.flush()
    return site


def _fetch_submissions(asset_uid):
    """Récupère toutes les soumissions d'un formulaire KoBo donné."""
    if not asset_uid or not Config.KOBO_TOKEN:
        return []

    url = f"{Config.KOBO_SERVER}/api/v2/assets/{asset_uid}/data.json"
    headers = {"Authorization": f"Token {Config.KOBO_TOKEN}"}
    resultats = []

    while url:
        reponse = requests.get(url, headers=headers, timeout=30)
        reponse.raise_for_status()
        payload = reponse.json()
        resultats.extend(payload.get("results", []))
        url = payload.get("next")  # pagination KoBo

    return resultats


def _parse_date(valeur, defaut=None):
    if not valeur:
        return defaut
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(valeur[:19], fmt).date()
        except ValueError:
            continue
    return defaut


def sync_finances():
    submissions = _fetch_submissions(Config.KOBO_ASSETS["finances"])
    for s in submissions:
        site = _get_or_create_site(s.get("nom_site", "Site inconnu"))
        entree = Finance(
            site_id=site.id,
            categorie=s.get("categorie_depense", "Non spécifiée"),
            periode=s.get("periode", ""),
            date_enregistrement=_parse_date(s.get("_submission_time")),
            montant_prevu=float(s.get("montant_prevu", 0) or 0),
            montant_realise=float(s.get("montant_realise", 0) or 0),
            devise=s.get("devise", "BIF"),
            justificatif_disponible=str(s.get("justificatif", "1")) in ("1", "true", "True"),
        )
        db.session.add(entree)
    db.session.commit()
    return len(submissions)


def sync_activites():
    submissions = _fetch_submissions(Config.KOBO_ASSETS["activites"])
    for s in submissions:
        site = _get_or_create_site(s.get("nom_site", "Site inconnu"))
        entree = Activite(
            site_id=site.id,
            nom_activite=s.get("nom_activite", "Activité"),
            type_activite=s.get("type_activite", ""),
            date_prevue=_parse_date(s.get("date_prevue"), defaut=datetime.today().date()),
            date_realisation=_parse_date(s.get("date_realisation")),
            statut=s.get("statut", "Planifiée"),
            nombre_beneficiaires_prevu=int(s.get("beneficiaires_prevus", 0) or 0),
            nombre_beneficiaires_touches=int(s.get("beneficiaires_touches", 0) or 0),
            observations=s.get("observations", ""),
        )
        db.session.add(entree)
    db.session.commit()
    return len(submissions)


def sync_formations():
    submissions = _fetch_submissions(Config.KOBO_ASSETS["formations"])
    for s in submissions:
        site = _get_or_create_site(s.get("nom_site", "Site inconnu"))
        entree = Formation(
            site_id=site.id,
            theme=s.get("theme_formation", "Formation"),
            date_session=_parse_date(s.get("date_session"), defaut=datetime.today().date()),
            formateur=s.get("formateur", ""),
            duree_heures=float(s.get("duree_heures", 0) or 0),
            participants_garcons=int(s.get("participants_garcons", 0) or 0),
            participants_filles=int(s.get("participants_filles", 0) or 0),
            participants_attendus=int(s.get("participants_attendus", 0) or 0),
        )
        db.session.add(entree)
    db.session.commit()
    return len(submissions)


def sync_acquis():
    submissions = _fetch_submissions(Config.KOBO_ASSETS["acquis"])
    for s in submissions:
        site = _get_or_create_site(s.get("nom_site", "Site inconnu"))
        entree = Acquis(
            site_id=site.id,
            indicateur=s.get("indicateur", "Indicateur"),
            date_evaluation=_parse_date(s.get("date_evaluation"), defaut=datetime.today().date()),
            score_pre_test=float(s.get("score_pre_test")) if s.get("score_pre_test") else None,
            score_post_test=float(s.get("score_post_test")) if s.get("score_post_test") else None,
            nombre_evalues=int(s.get("nombre_evalues", 0) or 0),
        )
        db.session.add(entree)
    db.session.commit()
    return len(submissions)


def synchroniser_tout():
    """Lance la synchronisation des quatre modules et renvoie un résumé."""
    resume = {}
    resume["finances"] = sync_finances()
    resume["activites"] = sync_activites()
    resume["formations"] = sync_formations()
    resume["acquis"] = sync_acquis()
    return resume
