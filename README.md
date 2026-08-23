# Dashboard de Suivi-Évaluation — Protection de l'Enfant

Application web locale (Flask + Python + HTML/CSS) pour le suivi-évaluation
d'une ONG intervenant dans le bien-être de l'enfant, couvrant 4 volets :

1. **Finances** — budget prévu vs réalisé, par site/catégorie/période
2. **Activités terrain** — planifiées vs réalisées, bénéficiaires touchés
3. **Formations** — sessions, participants (genre), taux de participation
4. **Acquis des bénéficiaires** — scores avant/après, progression par indicateur

Conçu pour un suivi multi-sites (10+ sites/écoles/zones d'intervention),
alimenté par des exports **KoBoToolbox**.

## 1. Installation

```bash
cd dashboard_ong
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Démarrage rapide (données de démonstration)

Sans configuration KoBo, l'application se lance directement avec des
données fictives réalistes (14 sites) pour que vous puissiez explorer et
présenter le dashboard immédiatement :

```bash
python seed_demo_data.py     # génère la base de données de démo
python app.py                 # démarre le serveur
```

Ouvrez ensuite **http://127.0.0.1:5000** dans votre navigateur.

## 3. Connexion à KoBoToolbox (données réelles)

### 3.1 Créer les formulaires sur KoBoToolbox

Créez **4 formulaires** distincts (un par module). Les noms de champs
suggérés (à adapter si besoin dans `kobo_sync.py`) :

| Module | Champs KoBo attendus |
|---|---|
| Finances | `nom_site`, `categorie_depense`, `periode`, `montant_prevu`, `montant_realise`, `devise`, `justificatif` |
| Activités | `nom_site`, `nom_activite`, `type_activite`, `date_prevue`, `date_realisation`, `statut`, `beneficiaires_prevus`, `beneficiaires_touches`, `observations` |
| Formations | `nom_site`, `theme_formation`, `date_session`, `formateur`, `duree_heures`, `participants_garcons`, `participants_filles`, `participants_attendus` |
| Acquis | `nom_site`, `indicateur`, `date_evaluation`, `score_pre_test`, `score_post_test`, `nombre_evalues` |

### 3.2 Récupérer votre jeton API

Dans KoBoToolbox : **Compte → Paramètres du compte → Jeton API**, copiez-le.

Pour chaque formulaire, l'UID se trouve dans l'URL du formulaire
(ex. `https://kf.kobotoolbox.org/#/forms/aXXXXXXXXXXXXXXXXXXXXX/` →
l'UID est `aXXXXXXXXXXXXXXXXXXXXX`).

### 3.3 Configurer les variables d'environnement

Copiez `.env.example` vers `.env` et complétez :

```bash
cp .env.example .env
```

```
USE_DEMO_DATA=0
KOBO_SERVER=https://kf.kobotoolbox.org
KOBO_TOKEN=votre_jeton_api
KOBO_ASSET_FINANCES=uid_formulaire_finances
KOBO_ASSET_ACTIVITES=uid_formulaire_activites
KOBO_ASSET_FORMATIONS=uid_formulaire_formations
KOBO_ASSET_ACQUIS=uid_formulaire_acquis
```

### 3.4 Synchroniser

Lancez l'application (`python app.py`) puis cliquez sur le bouton
**"⟳ Synchroniser KoBoToolbox"** dans la barre latérale. Les soumissions
sont importées dans la base locale (`data/suivi_evaluation.db`) et les
sites sont créés automatiquement à la première rencontre de leur nom.

Vous pouvez aussi automatiser la synchronisation (tâche planifiée /
cron) en appelant directement :
```bash
python -c "from app import app; from kobo_sync import synchroniser_tout; 
import contextlib
with app.app_context():
    print(synchroniser_tout())"
```

## 4. Structure du projet

```
dashboard_ong/
├── app.py                 # Application Flask (routes)
├── config.py              # Configuration (jeton KoBo, base de données)
├── models.py               # Modèles de données (Site, Finance, Activite, Formation, Acquis)
├── kobo_sync.py            # Import des données depuis l'API KoBoToolbox
├── utils.py                 # Calcul des indicateurs (KPI) par module
├── seed_demo_data.py        # Génération de données de démonstration
├── requirements.txt
├── templates/               # Pages HTML (Jinja2)
│   ├── base.html            # Structure commune (barre latérale, filtres)
│   ├── index.html           # Vue d'ensemble
│   ├── finances.html
│   ├── activites.html
│   ├── formations.html
│   └── acquis.html
└── static/
    ├── css/style.css        # Identité visuelle du dashboard
    └── js/                  # (les graphiques Chart.js sont inline dans les templates)
```

## 5. Personnalisation

- **Ajouter un site manuellement** : via le shell Flask
  (`flask shell` puis `Site(nom="...", province="...")`).
- **Changer les catégories/thèmes** : ce sont des champs texte libres,
  aucune modification de code nécessaire — ils apparaissent automatiquement
  dans les graphiques et filtres dès qu'ils existent dans les données.
- **Exporter un rapport** : les tableaux HTML de chaque page peuvent être
  copiés directement dans Excel, ou vous pouvez étendre `app.py` avec une
  route d'export PDF/Excel si besoin (dites-le-moi, je peux l'ajouter).

## 6. Prochaines étapes possibles

- Authentification (connexion par utilisateur/rôle)
- Export PDF automatique des rapports trimestriels
- Carte géographique des sites (via coordonnées GPS)
- Alertes automatiques par email en cas de dépassement budgétaire
