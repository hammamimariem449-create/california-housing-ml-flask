"""Entraînement, comparaison, évaluation et sauvegarde du modèle de Machine Learning."""

import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeRegressor

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "california_housing.csv"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"
FIGURES_DIR = BASE_DIR / "reports" / "figures"

FEATURES = [
    "MedInc",
    "HouseAge",
    "AveRooms",
    "AveBedrms",
    "Population",
    "AveOccup",
    "Latitude",
    "Longitude",
]
TARGET = "MedHouseVal"


def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Calcule MAE, MSE, RMSE et R2."""
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_true, y_pred))
    return {
        "MAE": round(mae, 4),
        "MSE": round(mse, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4),
    }


def build_models() -> dict:
    """Construit les différents modèles candidats pour comparaison."""
    return {
        "Régression Linéaire": Pipeline(
            [("scaler", StandardScaler()), ("regressor", LinearRegression())]
        ),
        "Régression Polynomiale (deg=2, Ridge)": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("poly", PolynomialFeatures(degree=2, include_bias=False)),
                ("regressor", Ridge(alpha=10.0, random_state=42)),
            ]
        ),
        "KNN (k=10)": Pipeline(
            [("scaler", StandardScaler()), ("regressor", KNeighborsRegressor(n_neighbors=10))]
        ),
        "Arbre de Décision (max_depth=10)": DecisionTreeRegressor(
            max_depth=10, min_samples_leaf=10, random_state=42
        ),
        "Forêt Aléatoire (Random Forest)": RandomForestRegressor(
            n_estimators=120,
            max_depth=18,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1,
        ),
    }


def save_evaluation_plots(
    comparison_df: pd.DataFrame,
    y_test: np.ndarray,
    y_pred: np.ndarray,
    best_model_name: str,
    feature_importances: dict,
) -> None:
    """Génère les graphiques d'évaluation : comparaison, résidus, prédictions, importances."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    # 5. Comparaison des modèles (RMSE et R2)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ordered_rmse = comparison_df.sort_values("RMSE", ascending=True)
    sns.barplot(
        data=ordered_rmse,
        x="RMSE",
        y="Modèle",
        hue="Modèle",
        palette="Blues_d",
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Comparaison par RMSE (plus bas = meilleur)")
    axes[0].set_xlabel("RMSE (x 100 000 $)")

    ordered_r2 = comparison_df.sort_values("R2", ascending=False)
    sns.barplot(
        data=ordered_r2,
        x="R2",
        y="Modèle",
        hue="Modèle",
        palette="Greens_d",
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("Comparaison par R² (plus élevé = meilleur)")
    axes[1].set_xlabel("Score R²")
    axes[1].set_xlim(0, 1.0)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "05_model_comparison.png", dpi=180)
    plt.close(fig)

    # 6. Graphique résiduel (résidus vs prédictions + distribution des résidus)
    residuals = y_test - y_pred
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    axes[0].scatter(y_pred, residuals, alpha=0.35, s=16, color="#2563eb")
    axes[0].axhline(0, color="#dc2626", linestyle="--", linewidth=2, label="Résidu nul (y=0)")
    axes[0].set_title(f"Graphique résiduel — {best_model_name}")
    axes[0].set_xlabel("Valeurs prédites (x 100 000 $)")
    axes[0].set_ylabel("Résidus (Réel - Prédit)")
    axes[0].legend()

    sns.histplot(residuals, bins=45, kde=True, color="#2563eb", ax=axes[1])
    axes[1].axvline(0, color="#dc2626", linestyle="--", linewidth=2)
    axes[1].set_title("Distribution des résidus sur le jeu de test")
    axes[1].set_xlabel("Résidu (x 100 000 $)")
    axes[1].set_ylabel("Fréquence")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "06_residual_plot.png", dpi=180)
    plt.close(fig)

    # 7. Valeurs réelles vs valeurs prédites
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(y_test, y_pred, alpha=0.35, s=16, color="#1d4ed8")
    lims = [0, max(float(np.max(y_test)), float(np.max(y_pred))) + 0.2]
    ax.plot(lims, lims, "--", color="#dc2626", linewidth=2, label="Prédiction parfaite (y = x)")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_title(f"Valeurs réelles vs prédites — {best_model_name}")
    ax.set_xlabel("Valeur réelle (x 100 000 $)")
    ax.set_ylabel("Valeur prédite (x 100 000 $)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "07_actual_vs_predicted.png", dpi=180)
    plt.close(fig)

    # 8. Importance des variables
    if feature_importances:
        imp_df = pd.DataFrame(
            {
                "Variable": list(feature_importances.keys()),
                "Importance": list(feature_importances.values()),
            }
        ).sort_values("Importance", ascending=False)
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        sns.barplot(
            data=imp_df,
            x="Importance",
            y="Variable",
            hue="Variable",
            palette="viridis",
            legend=False,
            ax=ax,
        )
        ax.set_title(f"Importance des variables — {best_model_name}")
        ax.set_xlabel("Importance relative")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "08_feature_importance.png", dpi=180)
        plt.close(fig)


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Jeu de données introuvable : {DATA_PATH}. Exécutez d'abord prepare_and_eda.py."
        )

    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = build_models()
    results = []
    trained_models = {}
    predictions = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        metrics = evaluate_predictions(y_test.to_numpy(), y_pred)
        results.append({"Modèle": name, **metrics})
        trained_models[name] = model
        predictions[name] = y_pred

    comparison_df = pd.DataFrame(results).sort_values("RMSE", ascending=True)
    best_row = comparison_df.iloc[0]
    best_model_name = str(best_row["Modèle"])
    best_model = trained_models[best_model_name]
    best_pred = predictions[best_model_name]

    # Paramètres de la régression linéaire (pour interprétation directe)
    lin_pipe = trained_models["Régression Linéaire"]
    lin_reg = lin_pipe.named_steps["regressor"]
    linear_coefficients = {
        feat: round(float(coef), 4)
        for feat, coef in zip(FEATURES, lin_reg.coef_)
    }
    linear_intercept = round(float(lin_reg.intercept_), 4)

    # Importances des variables du modèle retenu
    feature_importances = {}
    if hasattr(best_model, "feature_importances_"):
        feature_importances = {
            feat: round(float(imp), 4)
            for feat, imp in zip(FEATURES, best_model.feature_importances_)
        }

    # Statistiques des résidus sur le jeu de test
    residuals = y_test.to_numpy() - best_pred
    residual_stats = {
        "mean": round(float(np.mean(residuals)), 4),
        "std": round(float(np.std(residuals)), 4),
        "min": round(float(np.min(residuals)), 4),
        "max": round(float(np.max(residuals)), 4),
        "q25": round(float(np.percentile(residuals, 25)), 4),
        "median": round(float(np.median(residuals)), 4),
        "q75": round(float(np.percentile(residuals, 75)), 4),
    }

    # Plages des variables pour l'API et l'interface web
    feature_ranges = {}
    for feat in FEATURES:
        feature_ranges[feat] = {
            "min": round(float(df[feat].min()), 3),
            "max": round(float(df[feat].max()), 3),
            "median": round(float(df[feat].median()), 3),
            "mean": round(float(df[feat].mean()), 3),
        }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)

    payload = {
        "dataset": "California Housing (scikit-learn)",
        "target": TARGET,
        "target_unit": "100 000 USD",
        "features": FEATURES,
        "split": {
            "train_size": int(len(X_train)),
            "test_size": int(len(X_test)),
            "test_ratio": 0.2,
            "random_state": 42,
        },
        "selected_model": best_model_name,
        "selected_model_params": best_model.get_params()
        if hasattr(best_model, "get_params")
        else {},
        "selected_model_metrics": {
            "MAE": float(best_row["MAE"]),
            "MSE": float(best_row["MSE"]),
            "RMSE": float(best_row["RMSE"]),
            "R2": float(best_row["R2"]),
        },
        "comparison": comparison_df.to_dict(orient="records"),
        "linear_regression_params": {
            "intercept": linear_intercept,
            "standardized_coefficients": linear_coefficients,
        },
        "feature_importances": feature_importances,
        "residual_stats": residual_stats,
        "feature_ranges": feature_ranges,
    }

    # Nettoyer les types non-sérialisables éventuels dans get_params
    payload["selected_model_params"] = {
        k: (v if isinstance(v, (int, float, str, bool, type(None))) else str(v))
        for k, v in payload["selected_model_params"].items()
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    save_evaluation_plots(
        comparison_df, y_test.to_numpy(), best_pred, best_model_name, feature_importances
    )

    print("Comparaison des modèles :")
    print(comparison_df.to_string(index=False))
    print(f"\nModèle retenu : {best_model_name}")
    print(f"Modèle sauvegardé : {MODEL_PATH}")
    print(f"Métriques sauvegardées : {METRICS_PATH}")


if __name__ == "__main__":
    main()
