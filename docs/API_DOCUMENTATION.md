# Documentation Technique de l'API — Prédiction Immobilière

Cette API REST développée avec **Flask** expose le modèle de Machine Learning entraîné sur le jeu de données *California Housing* afin d'estimer la valeur médiane d'un logement à partir des caractéristiques d'un quartier.

- **URL de base locale** : `http://127.0.0.1:5000`
- **Format d'échange** : `application/json` (encodage UTF-8)
- **CORS** : Activé via `flask-cors`

---

## 1. Endpoints disponibles

### `GET /`
Sert l'interface web utilisateur (`static/index.html`) permettant de saisir les variables et d'appeler l'API depuis le navigateur.

---

### `GET /api/health`
Vérifie la disponibilité du service et le chargement du modèle `model/model.joblib`.

**Exemple de réponse (`200 OK`) :**
```json
{
  "status": "ok",
  "model_loaded": true,
  "model_name": "Forêt Aléatoire (Random Forest)"
}
```

---

### `GET /api/model-info`
Retourne les métriques d'évaluation du modèle sur le jeu de test (`MAE`, `MSE`, `RMSE`, `R2`), la liste des variables attendues, leurs plages statistiques et leur importance relative.

**Exemple de réponse (`200 OK`) :**
```json
{
  "dataset": "California Housing (scikit-learn)",
  "target": "MedHouseVal",
  "target_unit": "100 000 USD",
  "selected_model": "Forêt Aléatoire (Random Forest)",
  "metrics": {
    "MAE": 0.32,
    "MSE": 0.25,
    "RMSE": 0.50,
    "R2": 0.81
  },
  "features": [
    "MedInc", "HouseAge", "AveRooms", "AveBedrms",
    "Population", "AveOccup", "Latitude", "Longitude"
  ]
}
```

---

### `POST /api/predict`
Calcule la prédiction de la valeur médiane du logement pour un quartier donné.

#### Format d'entrée (JSON)

| Champ | Type | Unité / Description | Plage valide |
| :--- | :--- | :--- | :--- |
| `MedInc` | `float` | Revenu médian du quartier (en dizaines de milliers de $) | `0.1` à `20.0` |
| `HouseAge` | `float` | Âge médian des logements (années) | `1.0` à `100.0` |
| `AveRooms` | `float` | Nombre moyen de pièces par logement | `1.0` à `50.0` |
| `AveBedrms` | `float` | Nombre moyen de chambres par logement | `0.5` à `20.0` |
| `Population` | `float` | Population totale du secteur | `1.0` à `50000.0` |
| `AveOccup` | `float` | Nombre moyen d'occupants par logement | `0.5` à `50.0` |
| `Latitude` | `float` | Latitude géographique | `32.0` à `42.5` |
| `Longitude` | `float` | Longitude géographique | `-125.0` à `-113.5` |

**Exemple de requête :**
```json
{
  "MedInc": 5.2,
  "HouseAge": 25,
  "AveRooms": 6.1,
  "AveBedrms": 1.05,
  "Population": 1200,
  "AveOccup": 2.8,
  "Latitude": 37.77,
  "Longitude": -122.42
}
```

**Exemple de réponse (`200 OK`) :**
```json
{
  "prediction": 3.8421,
  "predicted_price_usd": 384210,
  "formatted_price_usd": "$384,210",
  "unit": "100 000 USD",
  "model": "Forêt Aléatoire (Random Forest)",
  "inputs": {
    "MedInc": 5.2,
    "HouseAge": 25.0,
    "AveRooms": 6.1,
    "AveBedrms": 1.05,
    "Population": 1200.0,
    "AveOccup": 2.8,
    "Latitude": 37.77,
    "Longitude": -122.42
  }
}
```

#### Gestion des erreurs (`400 Bad Request`)
- Corps JSON absent ou invalide :
```json
{
  "error": "Corps de requête invalide. Un objet JSON est attendu.",
  "expected_fields": ["MedInc", "HouseAge", "..."]
}
```
- Champs manquants :
```json
{
  "error": "Champs manquants : Longitude",
  "missing_fields": ["Longitude"]
}
```
- Valeur non numérique ou hors plage :
```json
{
  "error": "Validation échouée.",
  "details": ["MedInc hors plage autorisée (Revenu médian (entre 0.1 et 20.0, en x10 000 $))."]
}
```

---

## 2. Exemples d'appels et de tests

### Avec `curl` (Linux / macOS / Git Bash / Windows `curl.exe`)
```bash
curl.exe -X POST http://127.0.0.1:5000/api/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"MedInc\": 5.2, \"HouseAge\": 25, \"AveRooms\": 6.1, \"AveBedrms\": 1.05, \"Population\": 1200, \"AveOccup\": 2.8, \"Latitude\": 37.77, \"Longitude\": -122.42}"
```

### Avec PowerShell (`Invoke-RestMethod`)
```powershell
$body = @{
    MedInc = 5.2
    HouseAge = 25
    AveRooms = 6.1
    AveBedrms = 1.05
    Population = 1200
    AveOccup = 2.8
    Latitude = 37.77
    Longitude = -122.42
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/predict" -Method Post -ContentType "application/json" -Body $body
```

### Avec Postman
1. Créer une requête `POST` vers `http://127.0.0.1:5000/api/predict`.
2. Dans l'onglet **Headers**, ajouter `Content-Type: application/json`.
3. Dans l'onglet **Body**, sélectionner **raw** puis **JSON**, et coller l'exemple de requête ci-dessus.
4. Cliquer sur **Send** et vérifier le statut `200 OK`.
