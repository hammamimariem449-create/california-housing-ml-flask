# Mini-Projet Machine Learning — Prédiction de la Valeur Immobilière

**Établissement** : Institut Supérieur d'Informatique du Kef (ISI Kef) — Département d'Informatique  
**Filière** : L3 • **Année Universitaire** : 2025-2026  
**Matière** : Machine Learning • **Enseignante** : Raouia BOUABDALLAH  

---

## Structure du projet

```text
mini-projet-ml/
├── api/
│   └── app.py                  # API REST Flask et serveur de l'interface web
├── data/
│   └── california_housing.csv  # Jeu de données local (20 640 observations)
├── docs/
│   └── API_DOCUMENTATION.md    # Documentation technique de l'API
├── model/
│   ├── model.joblib            # Modèle ML entraîné et sérialisé
│   └── metrics.json            # Métriques, paramètres et plages des variables
├── reports/
│   ├── figures/                # Graphiques Seaborn / Matplotlib (EDA & Évaluation)
│   ├── eda_summary.json        # Statistiques descriptives générées
│   └── Rapport_Mini_Projet_ML.pdf  # Rapport final complet en PDF
├── src/
│   ├── prepare_and_eda.py      # Analyse exploratoire (EDA) et graphiques Seaborn
│   ├── train_and_evaluate.py   # Entraînement, comparaison, évaluation et sauvegarde
│   └── generate_report.py      # Génération automatique du rapport PDF (ReportLab)
├── static/
│   ├── index.html              # Application web (HTML5)
│   ├── style.css               # Mise en forme moderne (CSS3)
│   └── script.js               # Logique d'appel à l'API via fetch() (JS)
├── tests/
│   └── test_api.py             # Tests automatisés de l'API avec pytest
└── requirements.txt            # Dépendances Python
```

## Installation et exécution

1. Activer l'environnement virtuel (ou installer `requirements.txt`) :
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Exécuter l'analyse exploratoire et générer les graphiques :
```powershell
python src/prepare_and_eda.py
```

3. Entraîner et évaluer les modèles (sauvegarde `model/model.joblib`) :
```powershell
python src/train_and_evaluate.py
```

4. Lancer l'API Flask et l'application web :
```powershell
python api/app.py
```
Ouvrir ensuite `http://127.0.0.1:5000` dans votre navigateur.

5. Exécuter les tests automatisés :
```powershell
pytest -v
```

6. Regénérer le rapport PDF :
```powershell
python src/generate_report.py
```
