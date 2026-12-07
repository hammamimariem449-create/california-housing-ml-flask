"""Analyse exploratoire des données (EDA) sur le jeu California Housing."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.datasets import fetch_california_housing

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "california_housing.csv"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
SUMMARY_PATH = BASE_DIR / "reports" / "eda_summary.json"

FEATURE_DESCRIPTIONS = {
    "MedInc": "Revenu médian du quartier (en dizaines de milliers de $)",
    "HouseAge": "Âge médian des logements du quartier (en années)",
    "AveRooms": "Nombre moyen de pièces par logement",
    "AveBedrms": "Nombre moyen de chambres par logement",
    "Population": "Population totale du secteur",
    "AveOccup": "Nombre moyen d'occupants par logement",
    "Latitude": "Latitude géographique",
    "Longitude": "Longitude géographique",
    "MedHouseVal": "Valeur médiane du logement (en centaines de milliers de $)",
}


def load_or_fetch_dataset() -> pd.DataFrame:
    """Charge le CSV local ou télécharge le jeu California Housing."""
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)

    dataset = fetch_california_housing(as_frame=True)
    df = dataset.frame
    df.to_csv(DATA_PATH, index=False)
    return df


def compute_summary(df: pd.DataFrame) -> dict:
    """Calcule les statistiques descriptives, types, valeurs manquantes et corrélations."""
    desc = df.describe().round(4).to_dict()
    missing = df.isnull().sum().to_dict()
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
    corr_with_target = (
        df.corr(numeric_only=True)["MedHouseVal"]
        .sort_values(ascending=False)
        .round(4)
        .to_dict()
    )
    capped_count = int((df["MedHouseVal"] >= 5.0).sum())

    return {
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "duplicates": int(df.duplicated().sum()),
        "capped_target_count": capped_count,
        "capped_target_pct": round(capped_count / len(df) * 100, 2),
        "dtypes": dtypes,
        "missing_values": {k: int(v) for k, v in missing.items()},
        "describe": desc,
        "corr_with_target": corr_with_target,
        "feature_descriptions": FEATURE_DESCRIPTIONS,
    }


def generate_plots(df: pd.DataFrame) -> None:
    """Génère les graphiques d'analyse exploratoire avec Seaborn et Matplotlib."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    # 1. Distribution de la variable cible
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.histplot(df["MedHouseVal"], bins=40, kde=True, color="#2563eb", ax=axes[0])
    axes[0].set_title("Distribution de la valeur médiane des logements (MedHouseVal)")
    axes[0].set_xlabel("MedHouseVal (x 100 000 $)")
    axes[0].set_ylabel("Fréquence")

    sns.boxplot(x=df["MedHouseVal"], color="#60a5fa", ax=axes[1])
    axes[1].set_title("Boîte à moustaches de MedHouseVal")
    axes[1].set_xlabel("MedHouseVal (x 100 000 $)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "01_target_distribution.png", dpi=180)
    plt.close(fig)

    # 2. Matrice de corrélation
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    corr = df.corr(numeric_only=True)
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        square=True,
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title("Matrice de corrélation de Pearson entre les variables")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "02_correlation_heatmap.png", dpi=180)
    plt.close(fig)

    # 3. Relations clés : MedInc vs MedHouseVal et carte géographique
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sample_df = df.sample(n=min(3000, len(df)), random_state=42)
    sns.regplot(
        data=sample_df,
        x="MedInc",
        y="MedHouseVal",
        scatter_kws={"alpha": 0.35, "s": 15, "color": "#2563eb"},
        line_kws={"color": "#dc2626", "linewidth": 2},
        ax=axes[0],
    )
    axes[0].set_title("Relation Revenu Médian (MedInc) vs Prix (MedHouseVal)")
    axes[0].set_xlabel("MedInc (x 10 000 $)")
    axes[0].set_ylabel("MedHouseVal (x 100 000 $)")

    sc = axes[1].scatter(
        sample_df["Longitude"],
        sample_df["Latitude"],
        c=sample_df["MedHouseVal"],
        cmap="viridis",
        alpha=0.6,
        s=18,
    )
    cbar = plt.colorbar(sc, ax=axes[1])
    cbar.set_label("MedHouseVal (x 100 000 $)")
    axes[1].set_title("Répartition géographique des prix en Californie")
    axes[1].set_xlabel("Longitude")
    axes[1].set_ylabel("Latitude")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "03_key_relationships.png", dpi=180)
    plt.close(fig)

    # 4. Pairplot des variables principales
    selected_cols = ["MedInc", "HouseAge", "AveRooms", "Latitude", "MedHouseVal"]
    pair_sample = df[selected_cols].sample(n=min(1200, len(df)), random_state=42)
    pair_grid = sns.pairplot(
        pair_sample,
        diag_kind="kde",
        plot_kws={"alpha": 0.35, "s": 12, "color": "#1d4ed8"},
    )
    pair_grid.fig.suptitle(
        "Pairplot des variables principales (échantillon de 1 200 observations)",
        y=1.02,
    )
    pair_grid.savefig(FIGURES_DIR / "04_pairplot_selected.png", dpi=150, bbox_inches="tight")
    plt.close(pair_grid.fig)


def main() -> None:
    df = load_or_fetch_dataset()
    summary = compute_summary(df)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    generate_plots(df)
    print(f"EDA terminée : {summary['n_rows']} lignes, {summary['n_cols']} colonnes.")
    print(f"Résumé enregistré dans {SUMMARY_PATH}")
    print(f"Graphiques enregistrés dans {FIGURES_DIR}")


if __name__ == "__main__":
    main()
