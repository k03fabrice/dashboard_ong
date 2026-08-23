# -*- coding: utf-8 -*-
"""
Dashboard de Suivi-Évaluation — ONG Bien-être de l'Enfant
Point d'entrée de l'application Flask.

Lancement :  python app.py
Puis ouvrir : http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash

from config import Config
from models import init_db, db
import utils


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db(app)
    return app


app = create_app()


def _filtres_communs():
    """Récupère les filtres (site, période) envoyés en query string."""
    site_id = request.args.get("site_id", type=int)
    periode = request.args.get("periode", type=str) or None
    return site_id, periode


@app.context_processor
def injecter_globals():
    return {
        "sites_disponibles": utils.liste_sites(),
        "periodes_disponibles": utils.liste_periodes(),
    }


# --------------------------------------------------------------------- VUES
@app.route("/")
def accueil():
    site_id, periode = _filtres_communs()
    fin = utils.kpi_finances(site_id, periode)
    act = utils.kpi_activites(site_id)
    form = utils.kpi_formations(site_id)
    acq = utils.kpi_acquis(site_id)

    return render_template(
        "index.html",
        fin=fin, act=act, form=form, acq=acq,
        site_id=site_id, periode=periode,
        nb_sites=len(utils.liste_sites()),
    )


@app.route("/finances")
def finances():
    site_id, periode = _filtres_communs()
    fin = utils.kpi_finances(site_id, periode)
    return render_template("finances.html", fin=fin, site_id=site_id, periode=periode)


@app.route("/activites")
def activites():
    site_id, _ = _filtres_communs()
    act = utils.kpi_activites(site_id)
    return render_template("activites.html", act=act, site_id=site_id)


@app.route("/formations")
def formations():
    site_id, _ = _filtres_communs()
    form = utils.kpi_formations(site_id)
    return render_template("formations.html", form=form, site_id=site_id)


@app.route("/acquis")
def acquis():
    site_id, _ = _filtres_communs()
    acq = utils.kpi_acquis(site_id)
    return render_template("acquis.html", acq=acq, site_id=site_id)


# ------------------------------------------------------------ SYNCHRO KOBO
@app.route("/synchroniser", methods=["POST"])
def synchroniser():
    """Déclenche une synchronisation manuelle avec KoBoToolbox."""
    import kobo_sync
    try:
        resume = kobo_sync.synchroniser_tout()
        flash(
            f"Synchronisation réussie — "
            f"{resume['finances']} finances, {resume['activites']} activités, "
            f"{resume['formations']} formations, {resume['acquis']} mesures d'acquis importées.",
            "success",
        )
    except Exception as exc:
        flash(f"Échec de la synchronisation KoBoToolbox : {exc}", "danger")
    return redirect(request.referrer or url_for("accueil"))


# --------------------------------------------------------------- API JSON
# Utilisées par les graphiques Chart.js (voir static/js/main.js)
@app.route("/api/finances")
def api_finances():
    site_id, periode = _filtres_communs()
    kpi = utils.kpi_finances(site_id, periode)
    kpi.pop("lignes", None)  # les objets SQLAlchemy ne sont pas sérialisables en JSON
    return jsonify(kpi)


if __name__ == "__main__":
    app.run(debug=Config.DEBUG, port=5000)
