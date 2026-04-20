# EmploiCRM — Plateforme RH EMPLOI

Application **Streamlit** pour l’analyse des effectifs : import Excel (feuilles RH), KPIs, projections d’effectif et scoring de risque départ à la retraite (règles + modèle ML optionnel).

## Prérequis

- **Python 3.11.x** (64 bits) — recommandé pour correspondre aux versions figées dans `requirements.txt`.
- Un compte [GitHub](https://github.com) si vous publiez le dépôt

## Installation

```bash
# Cloner le dépôt
git clone https://github.com/VOTRE_UTILISATEUR/EmploiCRM.git
cd EmploiCRM

# Environnement virtuel (Windows PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
# python3 -m venv venv
# source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

Les dossiers `data/raw`, `data/processed`, `outputs` et `models` sont créés au premier lancement de l’app (ou utilisez les répertoires déjà présents avec les fichiers `.gitkeep`).

## Lancer l’application

Depuis la racine du projet, avec le venv activé :

```bash
streamlit run app.py
```

Ouvrez l’URL affichée dans le terminal (souvent [http://localhost:8501](http://localhost:8501)).

## Utilisation rapide

1. Aller dans la page **Import** et uploader un fichier Excel contenant au minimum les feuilles **PERSONNEL**, **DIRECTION**, **NATUREAGENT**.
2. Lancer l’ETL pour générer `data/processed/personnel_clean.parquet`.
3. Consulter **Dashboard**, **Projection**, **Prédiction** ; les paramètres globaux sont ajustables dans la barre latérale de la page d’accueil et dans `config/config.yml`.

Le mapping des colonnes Excel et les défauts (âge de retraite, horizons, etc.) se configurent dans **`config/config.yml`**.

## Tests (optionnel)

```bash
pytest
```

## Publier sur GitHub

1. Créez un nouveau dépôt vide sur GitHub (**sans** cocher « Add a README » si vous poussez un repo local déjà prêt).
2. En local, à la racine du projet :

```bash
git init
git add .
git commit -m "Initial commit: EmploiCRM Streamlit app"
git branch -M main
git remote add origin https://github.com/VOTRE_UTILISATEUR/EmploiCRM.git
git push -u origin main
```

Remplacez l’URL par la vôtre. Pour l’authentification, utilisez **HTTPS + Personal Access Token** ou **SSH** selon votre configuration GitHub.

### Fichiers exclus du dépôt

Le fichier `.gitignore` évite de versionner le dossier **`venv/`**, les caches Python, et le contenu sensible de **`data/`** et **`outputs/`**. Ne commitez pas de fichiers RH réels ; gardez-les en local uniquement.

## Dépannage

- **Erreur Meson / NumPy / « Unknown compiler »** : installez **Python 3.11 (64 bits)** depuis [python.org](https://www.python.org/downloads/releases/) (ex. 3.11.9), activez le lanceur `py`, supprimez le dossier `venv`, puis exécutez : `py -3.11 -m venv venv` et `pip install -r requirements.txt` dans le venv.
- **Erreur à l’écriture/lecture Parquet** : `pip install pyarrow` (inclus dans `requirements.txt`).
- **Feuilles Excel manquantes** : vérifier les noms de feuilles attendus dans l’Import et dans `config/config.yml`.
- **Politique d’exécution PowerShell** (activation du venv) :  
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Licence

Indiquez ici la licence de votre choix (projet interne, MIT, etc.).
