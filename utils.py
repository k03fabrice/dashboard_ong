# -*- coding: utf-8 -*-
"""
Fonctions de calcul des indicateurs (KPI) affichés sur le dashboard.
Séparées de app.py pour garder les routes Flask lisibles.
"""

from sqlalchemy import func
from models import db, Site, Finance, Activite, Formation, Acquis


def liste_sites():
    return Site.query.order_by(Site.nom).all()


def liste_periodes():
    periodes = [p[0] for p in db.session.query(Finance.periode).distinct().all()]
    return sorted(periodes)


# ---------------------------------------------------------------- FINANCES
def kpi_finances(site_id=None, periode=None):
    q = Finance.query
    if site_id:
        q = q.filter(Finance.site_id == site_id)
    if periode:
        q = q.filter(Finance.periode == periode)
    lignes = q.all()

    total_prevu = sum(l.montant_prevu for l in lignes) or 0
    total_realise = sum(l.montant_realise for l in lignes) or 0
    taux_global = round((total_realise / total_prevu) * 100, 1) if total_prevu else 0
    nb_sans_justificatif = sum(1 for l in lignes if not l.justificatif_disponible)

    par_categorie = {}
    for l in lignes:
        c = par_categorie.setdefault(l.categorie, {"prevu": 0, "realise": 0})
        c["prevu"] += l.montant_prevu
        c["realise"] += l.montant_realise

    par_site = {}
    for l in lignes:
        s = par_site.setdefault(l.site.nom, {"prevu": 0, "realise": 0})
        s["prevu"] += l.montant_prevu
        s["realise"] += l.montant_realise

    par_periode = {}
    for l in lignes:
        p = par_periode.setdefault(l.periode, {"prevu": 0, "realise": 0})
        p["prevu"] += l.montant_prevu
        p["realise"] += l.montant_realise

    return {
        "total_prevu": total_prevu,
        "total_realise": total_realise,
        "taux_global": taux_global,
        "ecart": total_realise - total_prevu,
        "nb_sans_justificatif": nb_sans_justificatif,
        "par_categorie": par_categorie,
        "par_site": par_site,
        "par_periode": dict(sorted(par_periode.items())),
        "lignes": lignes,
    }


# --------------------------------------------------------------- ACTIVITÉS
def kpi_activites(site_id=None):
    q = Activite.query
    if site_id:
        q = q.filter(Activite.site_id == site_id)
    lignes = q.all()

    total = len(lignes)
    realisees = [l for l in lignes if l.statut == "Réalisée"]
    retardees = [l for l in lignes if l.statut == "Retardée"]
    annulees = [l for l in lignes if l.statut == "Annulée"]
    planifiees = [l for l in lignes if l.statut == "Planifiée"]

    taux_realisation = round((len(realisees) / total) * 100, 1) if total else 0
    total_beneficiaires = sum(l.nombre_beneficiaires_touches for l in realisees)

    par_type = {}
    for l in lignes:
        t = par_type.setdefault(l.type_activite or "Non classé", {"total": 0, "realisees": 0})
        t["total"] += 1
        if l.statut == "Réalisée":
            t["realisees"] += 1

    par_site = {}
    for l in lignes:
        s = par_site.setdefault(l.site.nom, {"total": 0, "realisees": 0})
        s["total"] += 1
        if l.statut == "Réalisée":
            s["realisees"] += 1

    return {
        "total": total,
        "realisees": len(realisees),
        "retardees": len(retardees),
        "annulees": len(annulees),
        "planifiees": len(planifiees),
        "taux_realisation": taux_realisation,
        "total_beneficiaires": total_beneficiaires,
        "par_type": par_type,
        "par_site": par_site,
        "lignes": sorted(lignes, key=lambda l: l.date_prevue, reverse=True),
    }


# -------------------------------------------------------------- FORMATIONS
def kpi_formations(site_id=None):
    q = Formation.query
    if site_id:
        q = q.filter(Formation.site_id == site_id)
    lignes = q.all()

    total_sessions = len(lignes)
    total_participants = sum(l.total_participants for l in lignes)
    total_garcons = sum(l.participants_garcons for l in lignes)
    total_filles = sum(l.participants_filles for l in lignes)
    taux_participation_moyen = (
        round(sum(l.taux_participation for l in lignes) / total_sessions, 1)
        if total_sessions else 0
    )

    par_theme = {}
    for l in lignes:
        t = par_theme.setdefault(l.theme, {"sessions": 0, "participants": 0})
        t["sessions"] += 1
        t["participants"] += l.total_participants

    par_site = {}
    for l in lignes:
        s = par_site.setdefault(l.site.nom, {"sessions": 0, "participants": 0})
        s["sessions"] += 1
        s["participants"] += l.total_participants

    return {
        "total_sessions": total_sessions,
        "total_participants": total_participants,
        "total_garcons": total_garcons,
        "total_filles": total_filles,
        "taux_participation_moyen": taux_participation_moyen,
        "par_theme": par_theme,
        "par_site": par_site,
        "lignes": sorted(lignes, key=lambda l: l.date_session, reverse=True),
    }


# ------------------------------------------------------------------ ACQUIS
def kpi_acquis(site_id=None):
    q = Acquis.query
    if site_id:
        q = q.filter(Acquis.site_id == site_id)
    lignes = [l for l in q.all() if l.score_pre_test is not None and l.score_post_test is not None]

    total_mesures = len(lignes)
    moyenne_pre = round(sum(l.score_pre_test for l in lignes) / total_mesures, 1) if total_mesures else 0
    moyenne_post = round(sum(l.score_post_test for l in lignes) / total_mesures, 1) if total_mesures else 0
    progression_moyenne = round(moyenne_post - moyenne_pre, 1)
    total_beneficiaires_evalues = sum(l.nombre_evalues for l in lignes)

    par_indicateur = {}
    for l in lignes:
        d = par_indicateur.setdefault(l.indicateur, {"pre": [], "post": []})
        d["pre"].append(l.score_pre_test)
        d["post"].append(l.score_post_test)
    par_indicateur_moyennes = {
        k: {
            "pre": round(sum(v["pre"]) / len(v["pre"]), 1),
            "post": round(sum(v["post"]) / len(v["post"]), 1),
        }
        for k, v in par_indicateur.items()
    }

    par_site = {}
    for l in lignes:
        s = par_site.setdefault(l.site.nom, {"pre": [], "post": []})
        s["pre"].append(l.score_pre_test)
        s["post"].append(l.score_post_test)
    par_site_moyennes = {
        k: {
            "pre": round(sum(v["pre"]) / len(v["pre"]), 1),
            "post": round(sum(v["post"]) / len(v["post"]), 1),
        }
        for k, v in par_site.items()
    }

    return {
        "total_mesures": total_mesures,
        "moyenne_pre": moyenne_pre,
        "moyenne_post": moyenne_post,
        "progression_moyenne": progression_moyenne,
        "total_beneficiaires_evalues": total_beneficiaires_evalues,
        "par_indicateur": par_indicateur_moyennes,
        "par_site": par_site_moyennes,
        "lignes": sorted(lignes, key=lambda l: l.date_evaluation, reverse=True),
    }
