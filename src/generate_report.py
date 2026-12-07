"""Génération du rapport final en PDF pour le Mini-Projet Machine Learning."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
EDA_PATH = BASE_DIR / "reports" / "eda_summary.json"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
PDF_PATH = BASE_DIR / "reports" / "Rapport_Mini_Projet_ML.pdf"


def register_fonts() -> tuple[str, str, str, str]:
    """Enregistre les polices TrueType Windows si disponibles pour un rendu UTF-8 propre."""
    fonts_dir = Path("C:/Windows/Fonts")
    arial = fonts_dir / "arial.ttf"
    arial_bd = fonts_dir / "arialbd.ttf"
    arial_it = fonts_dir / "ariali.ttf"
    consola = fonts_dir / "consola.ttf"

    if arial.exists() and arial_bd.exists():
        pdfmetrics.registerFont(TTFont("CustomSans", str(arial)))
        pdfmetrics.registerFont(TTFont("CustomSans-Bold", str(arial_bd)))
        if arial_it.exists():
            pdfmetrics.registerFont(TTFont("CustomSans-Italic", str(arial_it)))
        else:
            pdfmetrics.registerFont(TTFont("CustomSans-Italic", str(arial)))
        pdfmetrics.registerFontFamily(
            "CustomSans",
            normal="CustomSans",
            bold="CustomSans-Bold",
            italic="CustomSans-Italic",
        )
        mono_font = "Courier"
        if consola.exists():
            pdfmetrics.registerFont(TTFont("CustomMono", str(consola)))
            mono_font = "CustomMono"
        return "CustomSans", "CustomSans-Bold", "CustomSans-Italic", mono_font

    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier"


def build_styles(font_regular: str, font_bold: str, font_italic: str, font_mono: str):
    """Construit les styles typographiques du rapport."""
    styles = getSampleStyleSheet()
    primary = colors.HexColor("#1e3a8a")
    dark = colors.HexColor("#0f172a")
    muted = colors.HexColor("#475569")

    custom = {
        "CoverSchool": ParagraphStyle(
            "CoverSchool",
            parent=styles["Normal"],
            fontName=font_bold,
            fontSize=12,
            leading=16,
            alignment=TA_CENTER,
            textColor=dark,
        ),
        "CoverMeta": ParagraphStyle(
            "CoverMeta",
            parent=styles["Normal"],
            fontName=font_regular,
            fontSize=10.5,
            leading=15,
            alignment=TA_CENTER,
            textColor=muted,
        ),
        "CoverTitle": ParagraphStyle(
            "CoverTitle",
            parent=styles["Title"],
            fontName=font_bold,
            fontSize=22,
            leading=28,
            alignment=TA_CENTER,
            textColor=primary,
            spaceAfter=10,
        ),
        "CoverSubtitle": ParagraphStyle(
            "CoverSubtitle",
            parent=styles["Normal"],
            fontName=font_italic,
            fontSize=13,
            leading=18,
            alignment=TA_CENTER,
            textColor=dark,
        ),
        "H1": ParagraphStyle(
            "H1",
            parent=styles["Heading1"],
            fontName=font_bold,
            fontSize=14.5,
            leading=19,
            textColor=primary,
            spaceBefore=14,
            spaceAfter=8,
        ),
        "H2": ParagraphStyle(
            "H2",
            parent=styles["Heading2"],
            fontName=font_bold,
            fontSize=11.5,
            leading=15,
            textColor=dark,
            spaceBefore=10,
            spaceAfter=5,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=font_regular,
            fontSize=10,
            leading=14.5,
            alignment=TA_JUSTIFY,
            textColor=dark,
            spaceAfter=6,
        ),
        "Bullet": ParagraphStyle(
            "Bullet",
            parent=styles["Normal"],
            fontName=font_regular,
            fontSize=9.8,
            leading=14,
            leftIndent=14,
            textColor=dark,
            spaceAfter=3,
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=styles["Normal"],
            fontName=font_italic,
            fontSize=8.8,
            leading=12,
            alignment=TA_CENTER,
            textColor=muted,
            spaceBefore=3,
            spaceAfter=10,
        ),
        "Code": ParagraphStyle(
            "Code",
            parent=styles["Code"],
            fontName=font_mono,
            fontSize=8.2,
            leading=11.5,
            backColor=colors.HexColor("#f1f5f9"),
            borderColor=colors.HexColor("#cbd5e1"),
            borderWidth=0.6,
            borderPadding=6,
            textColor=dark,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=styles["Normal"],
            fontName=font_regular,
            fontSize=8.6,
            leading=11.5,
            alignment=TA_LEFT,
            textColor=dark,
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=styles["Normal"],
            fontName=font_bold,
            fontSize=8.8,
            leading=11.5,
            alignment=TA_LEFT,
            textColor=colors.white,
        ),
    }
    return custom


def make_table(data: list[list], col_widths: list[float], styles: dict) -> Table:
    """Crée un tableau stylisé."""
    formatted = []
    for row_idx, row in enumerate(data):
        styled_row = []
        for cell in row:
            style = styles["TableHeader"] if row_idx == 0 else styles["TableCell"]
            styled_row.append(Paragraph(str(cell), style))
        formatted.append(styled_row)

    table = Table(formatted, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def add_figure(story: list, filename: str, caption: str, width_cm: float, styles: dict) -> None:
    """Ajoute une figure PNG redimensionnée proportionnellement avec sa légende."""
    img_path = FIGURES_DIR / filename
    if not img_path.exists():
        return
    img = Image(str(img_path))
    target_w = width_cm * cm
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth = target_w
    img.drawHeight = target_w * ratio
    img.hAlign = "CENTER"
    story.append(Spacer(1, 4))
    story.append(img)
    story.append(Paragraph(caption, styles["Caption"]))


def header_footer(canvas, doc):
    """En-tête et pied de page sur les pages de contenu."""
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
    canvas.setLineWidth(0.5)
    canvas.line(2 * cm, A4[1] - 1.55 * cm, A4[0] - 2 * cm, A4[1] - 1.55 * cm)
    canvas.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(2 * cm, A4[1] - 1.35 * cm, "ISI Kef • L3 • Mini-Projet Machine Learning (2025-2026)")
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 1.35 * cm, "Prédiction Immobilière & API Flask")
    canvas.drawString(2 * cm, 1.1 * cm, "Enseignante : Raouia BOUABDALLAH")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf() -> None:
    if not EDA_PATH.exists() or not METRICS_PATH.exists():
        raise FileNotFoundError(
            "Exécutez prepare_and_eda.py et train_and_evaluate.py avant generate_report.py."
        )

    with open(EDA_PATH, "r", encoding="utf-8") as f:
        eda = json.load(f)
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    f_reg, f_bold, f_it, f_mono = register_fonts()
    styles = build_styles(f_reg, f_bold, f_it, f_mono)

    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2.1 * cm,
        bottomMargin=2 * cm,
        title="Rapport Mini-Projet Machine Learning - ISI Kef",
    )

    story = []

    # ---------------- PAGE DE GARDE ----------------
    header_table = Table(
        [
            [
                Paragraph("Institut Supérieur d'Informatique du Kef<br/>Département d'Informatique", styles["CoverSchool"]),
                Paragraph("Filière : L3<br/>AU : 2025-2026", styles["CoverSchool"]),
            ]
        ],
        colWidths=[10.5 * cm, 6.5 * cm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#1e3a8a")),
                ("INNERGRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#94a3b8")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(header_table)
    story.append(Spacer(1, 0.7 * cm))
    story.append(Paragraph("Matière : Machine Learning — Enseignante : Raouia BOUABDALLAH", styles["CoverMeta"]))
    story.append(Spacer(1, 3.2 * cm))

    story.append(Paragraph("Rapport de Mini-Projet Machine Learning", styles["CoverTitle"]))
    story.append(
        Paragraph(
            "Construction, Évaluation et Déploiement d'un Modèle de Prédiction Immobilière avec API Flask et Application Web",
            styles["CoverSubtitle"],
        )
    )
    story.append(Spacer(1, 2.5 * cm))

    info_box = Table(
        [
            [
                Paragraph(
                    "<b>Thème retenu :</b> Régression supervisée (Prédiction de la valeur médiane des logements — California Housing)<br/>"
                    f"<b>Modèle principal retenu :</b> {metrics['selected_model']}<br/>"
                    "<b>Stack technique :</b> Python, Pandas, NumPy, Seaborn, Matplotlib, Scikit-learn, Joblib, Flask, HTML/CSS/JS<br/>"
                    "<b>Réalisé par :</b> [Nom et Prénom de l'étudiant(e) / Binôme]",
                    styles["Body"],
                )
            ]
        ],
        colWidths=[17 * cm],
    )
    info_box.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#bfdbfe")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ]
        )
    )
    story.append(info_box)
    story.append(Spacer(1, 3.2 * cm))
    story.append(Paragraph("Année Universitaire 2025 - 2026", styles["CoverMeta"]))
    story.append(PageBreak())

    # ---------------- 1. INTRODUCTION ----------------
    story.append(Paragraph("1. Introduction et objectif du projet", styles["H1"]))
    story.append(
        Paragraph(
            "L'objectif de ce mini-projet est de concevoir une chaîne complète de Machine Learning, "
            "allant de l'analyse exploratoire des données jusqu'au déploiement en production d'un modèle "
            "prédictif exposé via une API REST Python (Flask) et consommé par une application web interactive.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "Nous avons choisi une problématique de <b>régression supervisée</b> : l'estimation de la valeur "
            "médiane d'un logement en Californie (<i>California Housing</i>) à partir de caractéristiques "
            "socio-économiques, démographiques et géographiques du quartier. Ce choix permet d'illustrer "
            "l'ensemble du pipeline ML : préparation des données, visualisation avec Seaborn, entraînement "
            "et comparaison de plusieurs familles de modèles, évaluation par métriques de régression "
            "(MAE, MSE, RMSE, R²) accompagnée d'une analyse des résidus, puis intégration dans une "
            "architecture web client-serveur.",
            styles["Body"],
        )
    )

    # ---------------- 2. DESCRIPTION DU JEU DE DONNÉES ----------------
    story.append(Paragraph("2. Description du jeu de données et analyse exploratoire", styles["H1"]))
    story.append(
        Paragraph(
            f"Le jeu de données utilisé (<i>California Housing</i>, issu de Scikit-learn et sauvegardé localement "
            f"dans <code>data/california_housing.csv</code>) comporte <b>{eda['n_rows']:,} observations</b> "
            f"et <b>{eda['n_cols']} variables numériques</b> (8 variables explicatives et 1 variable cible : "
            f"<code>MedHouseVal</code>). Aucune valeur manquante ni aucun doublon n'ont été détectés "
            f"(0 valeur manquante sur l'ensemble des colonnes, {eda['duplicates']} doublon).",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            f"Une particularité importante mise en évidence lors de l'exploration concerne la variable cible "
            f"<code>MedHouseVal</code> : <b>{eda['capped_target_count']} observations ({eda['capped_target_pct']} %)</b> "
            f"sont plafonnées à la valeur maximale de <code>5.00001</code> (soit 500 000 $), ce qui explique "
            f"certains effets de borne dans les prédictions et les résidus.",
            styles["Body"],
        )
    )

    # Tableau descriptif des variables
    var_rows = [["Variable", "Type", "Manquants", "Moyenne", "Écart-type", "Min / Max", "Corr. cible"]]
    for col, dtype in eda["dtypes"].items():
        stats = eda["describe"][col]
        var_rows.append(
            [
                col,
                dtype,
                eda["missing_values"][col],
                f"{stats['mean']:.2f}",
                f"{stats['std']:.2f}",
                f"{stats['min']:.2f} / {stats['max']:.2f}",
                f"{eda['corr_with_target'][col]:+.3f}",
            ]
        )
    story.append(make_table(var_rows, [2.5 * cm, 1.7 * cm, 2.2 * cm, 2.0 * cm, 2.1 * cm, 3.5 * cm, 2.3 * cm], styles))
    story.append(Spacer(1, 0.3 * cm))

    add_figure(
        story,
        "01_target_distribution.png",
        "Figure 1 : Distribution et boîte à moustaches de la variable cible MedHouseVal (en centaines de milliers de $).",
        15.5,
        styles,
    )
    add_figure(
        story,
        "02_correlation_heatmap.png",
        "Figure 2 : Matrice de corrélation de Pearson entre toutes les variables du jeu de données.",
        13.5,
        styles,
    )

    story.append(Paragraph("2.1 Interprétation des corrélations et choix des variables", styles["H2"]))
    story.append(
        Paragraph(
            "L'analyse de la matrice de corrélation (Figure 2) et des relations bivariées (Figures 3 et 4) "
            "montre que <b>MedInc</b> (revenu médian du quartier) est la variable la plus fortement corrélée "
            "avec le prix des logements (<code>r = +0.688</code>). <b>AveRooms</b> présente également une "
            "corrélation positive modérée (<code>r = +0.152</code>), tandis que <b>Latitude</b> (<code>r = -0.144</code>) "
            "et <b>Longitude</b> capturent un gradient géographique fort : les zones côtières (San Francisco, Los Angeles) "
            "affichent des prix nettement plus élevés que l'intérieur des terres.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "Les 8 variables ont toutes été conservées dans le jeu d'entrée : bien que <code>Population</code> "
            "(<code>r = -0.025</code>) ou <code>AveOccup</code> (<code>r = -0.024</code>) aient une faible "
            "corrélation linéaire globale avec la cible, elles apportent des informations utiles aux modèles "
            "non linéaires (arbres de décision et forêts aléatoires) lorsqu'elles sont combinées aux coordonnées "
            "géographiques.",
            styles["Body"],
        )
    )

    add_figure(
        story,
        "03_key_relationships.png",
        "Figure 3 : Relation linéaire Revenu Médian vs Prix (gauche) et carte géographique des prix (droite).",
        15.8,
        styles,
    )
    add_figure(
        story,
        "04_pairplot_selected.png",
        "Figure 4 : Pairplot Seaborn des variables principales sur un échantillon de 1 200 observations.",
        14.8,
        styles,
    )

    # ---------------- 3. MODÉLISATION ----------------
    story.append(Paragraph("3. Modélisation et justification du modèle choisi", styles["H1"]))
    split_info = metrics["split"]
    story.append(
        Paragraph(
            f"Le jeu de données a été divisé aléatoirement en un ensemble d'apprentissage de "
            f"<b>{split_info['train_size']:,} observations (80 %)</b> et un ensemble de test de "
            f"<b>{split_info['test_size']:,} observations (20 %)</b> avec <code>random_state=42</code> "
            f"afin de garantir la reproductibilité des résultats.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "Conformément aux recommandations du projet, nous avons entraîné et comparé cinq approches : "
            "la <b>Régression Linéaire</b>, la <b>Régression Polynomiale (degré 2 avec régularisation Ridge)</b>, "
            "l'algorithme des <b>K-Plus Proches Voisins (KNN, k=10)</b>, l'<b>Arbre de Décision</b> et une "
            "<b>Forêt Aléatoire (Random Forest)</b>. Les modèles sensibles à l'échelle des données (Linéaire, "
            "Polynomiale, KNN) ont été encapsulés dans un <code>Pipeline</code> incluant un <code>StandardScaler</code>.",
            styles["Body"],
        )
    )

    # Tableau de comparaison des modèles
    comp_rows = [["Modèle évalué", "MAE", "MSE", "RMSE", "Score R²"]]
    for row in metrics["comparison"]:
        comp_rows.append(
            [
                row["Modèle"],
                f"{row['MAE']:.4f}",
                f"{row['MSE']:.4f}",
                f"{row['RMSE']:.4f}",
                f"{row['R2']:.4f}",
            ]
        )
    story.append(make_table(comp_rows, [6.8 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm], styles))
    story.append(Spacer(1, 0.25 * cm))

    add_figure(
        story,
        "05_model_comparison.png",
        "Figure 5 : Comparaison des performances (RMSE et R²) entre les cinq modèles candidats.",
        15.5,
        styles,
    )

    story.append(Paragraph("3.1 Justification du modèle retenu et interprétation des paramètres", styles["H2"]))
    sel_m = metrics["selected_model_metrics"]
    story.append(
        Paragraph(
            f"Le modèle retenu pour le déploiement est la <b>{metrics['selected_model']}</b>, car il obtient "
            f"les meilleures performances sur l'ensemble de test (<b>RMSE = {sel_m['RMSE']:.4f}</b>, "
            f"<b>R² = {sel_m['R2']:.4f}</b>), surpassant nettement la régression linéaire et l'arbre de décision seul. "
            f"Ce résultat s'explique par le fait que le marché immobilier californien dépend de relations fortement "
            f"non linéaires et d'interactions spatiales (Latitude × Longitude) qu'un ensemble d'arbres capture efficacement "
            f"tout en réduisant la variance par rapport à un arbre unique.",
            styles["Body"],
        )
    )

    # Paramètres et importances
    lin_params = metrics["linear_regression_params"]
    story.append(
        Paragraph(
            f"<b>Interprétation des paramètres obtenus :</b><br/>"
            f"• <i>Hyperparamètres du modèle retenu :</i> <code>n_estimators=120</code> arbres, profondeur maximale "
            f"<code>max_depth=18</code> et <code>min_samples_leaf=3</code> afin d'éviter le surapprentissage.<br/>"
            f"• <i>Coefficients standardisés de la Régression Linéaire (ordonnée à l'origine = {lin_params['intercept']:.4f}) :</i> "
            f"ils confirment le sens d'influence de chaque variable : <code>MedInc</code> ({lin_params['standardized_coefficients']['MedInc']:+.4f}) "
            f"augmente fortement le prix, tandis que <code>Latitude</code> ({lin_params['standardized_coefficients']['Latitude']:+.4f}) "
            f"et <code>Longitude</code> ({lin_params['standardized_coefficients']['Longitude']:+.4f}) traduisent l'effet côtier.<br/>"
            f"• <i>Importances des variables (Random Forest) :</i> le revenu médian (<code>MedInc</code>) et la localisation "
            f"(<code>Latitude</code>, <code>Longitude</code>) contribuent à la majorité de la réduction d'erreur.",
            styles["Body"],
        )
    )

    if metrics.get("feature_importances"):
        imp_rows = [["Variable", "Importance Random Forest", "Coefficient Linéaire (standardisé)"]]
        for feat in metrics["features"]:
            imp_val = metrics["feature_importances"].get(feat, 0.0)
            coef_val = lin_params["standardized_coefficients"].get(feat, 0.0)
            imp_rows.append([feat, f"{imp_val:.4f} ({imp_val * 100:.1f} %)", f"{coef_val:+.4f}"])
        story.append(make_table(imp_rows, [4.5 * cm, 6.0 * cm, 6.0 * cm], styles))
        story.append(Spacer(1, 0.2 * cm))

        add_figure(
            story,
            "08_feature_importance.png",
            "Figure 6 : Importance relative des variables explicatives dans le modèle Random Forest.",
            13.5,
            styles,
        )

    # ---------------- 4. ÉVALUATION ----------------
    story.append(Paragraph("4. Évaluation du modèle et interprétation des résultats", styles["H1"]))
    story.append(
        Paragraph(
            f"Sur les {split_info['test_size']:,} logements du jeu de test, le modèle retenu atteint une erreur "
            f"absolue moyenne (<b>MAE</b>) de <b>{sel_m['MAE']:.4f}</b> (soit environ <b>{int(sel_m['MAE'] * 100000):,} $</b>), "
            f"une erreur quadratique moyenne (<b>MSE</b>) de <b>{sel_m['MSE']:.4f}</b> et une racine carrée de l'erreur "
            f"quadratique moyenne (<b>RMSE</b>) de <b>{sel_m['RMSE']:.4f}</b> (soit environ <b>{int(sel_m['RMSE'] * 100000):,} $</b>), "
            f"avec un coefficient de détermination <b>R² = {sel_m['R2']:.4f}</b> (plus de {sel_m['R2'] * 100:.1f} % de la "
            f"variance expliquée).",
            styles["Body"],
        )
    )

    res_stats = metrics["residual_stats"]
    story.append(
        Paragraph(
            f"<b>Analyse du graphique résiduel (Figure 7) :</b> les résidus (<i>y réel - y prédit</i>) ont une moyenne "
            f"de <b>{res_stats['mean']:+.4f}</b> (très proche de zéro, confirmant l'absence de biais systématique), "
            f"une médiane de <b>{res_stats['median']:+.4f}</b> et un écart-type de <b>{res_stats['std']:.4f}</b>. "
            f"La distribution des résidus suit une forme approximativement symétrique en cloche centrée sur 0. "
            f"On observe toutefois quelques résidus positifs plus importants pour les logements dont la valeur réelle "
            f"est plafonnée à <code>5.0</code> (500 000 $), ainsi qu'une légère dispersion croissante (hétéroscédasticité) "
            f"pour les biens haut de gamme.",
            styles["Body"],
        )
    )

    add_figure(
        story,
        "06_residual_plot.png",
        "Figure 7 : Graphique résiduel (résidus vs valeurs prédites) et distribution des résidus sur le jeu de test.",
        15.8,
        styles,
    )
    add_figure(
        story,
        "07_actual_vs_predicted.png",
        "Figure 8 : Comparaison entre les valeurs réelles et les valeurs prédites par le modèle retenu.",
        11.8,
        styles,
    )

    # ---------------- 5. DÉPLOIEMENT API + WEB ----------------
    story.append(Paragraph("5. Déploiement du modèle (API Flask et Application Web)", styles["H1"]))
    story.append(
        Paragraph(
            "Le modèle entraîné a été sérialisé avec <code>joblib</code> dans le fichier <code>model/model.joblib</code>, "
            "accompagné de ses métriques et plages de validation dans <code>model/metrics.json</code>. "
            "Une API REST a ensuite été développée avec <b>Flask</b> (<code>api/app.py</code>) afin de charger le "
            "modèle au démarrage et d'exposer les routes suivantes :",
            styles["Body"],
        )
    )

    api_rows = [
        ["Méthode & Route", "Rôle", "Format Entrée / Sortie"],
        ["GET /", "Sert l'application web HTML/CSS/JS", "Retourne static/index.html"],
        ["GET /api/health", "Vérifie l'état de l'API et du modèle", "JSON {status, model_loaded, model_name}"],
        ["GET /api/model-info", "Expose les métriques et variables", "JSON {selected_model, metrics, features}"],
        ["POST /api/predict", "Prédit la valeur médiane du bien", "JSON 8 variables -> {prediction, predicted_price_usd}"],
    ]
    story.append(make_table(api_rows, [3.8 * cm, 5.8 * cm, 6.9 * cm], styles))
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph("5.1 Documentation technique et tests de l'API", styles["H2"]))
    story.append(
        Paragraph(
            "L'endpoint <code>POST /api/predict</code> valide systématiquement la présence des 8 champs requis, "
            "leur type numérique et leur appartenance aux bornes réalistes (ex. Latitude entre 32.0 et 42.5). "
            "En cas d'erreur de saisie, l'API renvoie un statut HTTP <code>400 Bad Request</code> accompagné d'un "
            "message explicite. L'API a été validée par une suite de 6 tests automatisés (<code>pytest</code>) "
            "ainsi que par des requêtes directes en ligne de commande :",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            'curl -X POST http://127.0.0.1:5000/api/predict ^<br/>'
            '  -H "Content-Type: application/json" ^<br/>'
            '  -d "{\\"MedInc\\":5.2,\\"HouseAge\\":25,\\"AveRooms\\":6.1,\\"AveBedrms\\":1.05,'
            '\\"Population\\":1200,\\"AveOccup\\":2.8,\\"Latitude\\":37.77,\\"Longitude\\":-122.42}"',
            styles["Code"],
        )
    )

    story.append(Paragraph("5.2 Interface web utilisateur", styles["H2"]))
    story.append(
        Paragraph(
            "L'interface web (<code>static/index.html</code>, <code>static/style.css</code>, <code>static/script.js</code>) "
            "propose un formulaire clair et intuitif permettant de saisir les 8 caractéristiques d'un quartier ou de charger "
            "l'un des trois profils prédéfinis (<i>Quartier modeste</i>, <i>Quartier moyen</i>, <i>Quartier côtier aisé</i>). "
            "Lors de la soumission, le script JavaScript envoie une requête asynchrone <code>fetch()</code> vers "
            "<code>/api/predict</code>, affiche le prix estimé en dollars avec une jauge visuelle, présente les métriques "
            "du modèle chargées depuis <code>/api/model-info</code> et conserve un historique des estimations de la session.",
            styles["Body"],
        )
    )
    add_figure(
        story,
        "09_webapp_screenshot.png",
        "Figure 9 : Capture de l'interface web affichant une prédiction ($428,370), les métriques et l'historique.",
        13.5,
        styles,
    )

    # ---------------- 6. CONCLUSION ----------------
    story.append(Paragraph("6. Conclusion et pistes d'amélioration", styles["H1"]))
    story.append(
        Paragraph(
            f"Ce projet a permis de mettre en œuvre l'ensemble du cycle de vie d'un système de Machine Learning : "
            f"analyse exploratoire approfondie (EDA), comparaison rigoureuse de cinq algorithmes de régression, "
            f"évaluation quantitative et graphique (MAE, MSE, RMSE, R², graphique résiduel), déploiement sous "
            f"forme d'API REST Flask validée par des tests automatisés et création d'une application web ergonomique.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Pistes d'amélioration envisagées :</b><br/>"
            "• <i>Ingénierie de caractéristiques (Feature Engineering) :</i> créer des ratios métier pertinents "
            "(ex. proportion de chambres <code>AveBedrms / AveRooms</code>, distance aux grands centres côtiers).<br/>"
            "• <i>Optimisation avancée :</i> tester des modèles de Gradient Boosting (XGBoost, LightGBM, HistGradientBoosting) "
            "avec recherche d'hyperparamètres par validation croisée (<code>GridSearchCV</code>).<br/>"
            "• <i>Déploiement cloud :</i> conteneuriser l'application avec Docker et ajouter une carte interactive "
            "(Leaflet) dans l'interface web pour sélectionner directement la latitude et la longitude par clic.",
            styles["Body"],
        )
    )

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Rapport PDF généré avec succès : {PDF_PATH}")


if __name__ == "__main__":
    generate_pdf()
