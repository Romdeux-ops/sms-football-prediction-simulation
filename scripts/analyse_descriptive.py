"""Analyse descriptive de la SMS (prédiction et simulation de matchs de football).

Usage :
    python analyse_descriptive.py <classeur_extraction.xlsx> <dossier_sortie>

Lit l'onglet « Extraction » (en-têtes ligne 2, données à partir de la ligne 3),
écarte les lignes exclues (colonne « Validation Romain » commençant par « exclu »),
écrit les effectifs en CSV dans <dossier_sortie>/effectifs et les figures
(PDF et PNG) dans <dossier_sortie>/figures.

Conventions de comptage :
- une case oui/non compte seulement si elle vaut « oui » ;
- les « non trouvé » et « non applicable » sont comptés à part dans les CSV ;
- une étude peut compter dans plusieurs catégories (familles, paramètres,
  métriques, sorties, compétitions) ;
- hybride = au moins deux familles cochées ; il compte dans chaque famille.

Dépendances : openpyxl, matplotlib (testé avec matplotlib 3.11).
"""

import csv
import re
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import openpyxl  # noqa: E402

BLEU = "#257de0"
TEXTE = "#191919"
TEXTE_2 = "#666666"
GRILLE = "#e6e6e6"

FAMILLES = [
    ("Poisson et variantes", "Poisson et variantes"),
    ("Markov, semi-Markov, MDP", "Markov, semi-Markov, MDP"),
    ("Apprentissage automatique ou profond", "Apprentissage automatique\nou profond"),
    ("Évaluation", "Évaluation"),
    ("Autre", "Autre"),
]
PARAMETRES = [
    ("Résultats passés", "Résultats\npassés"),
    ("Classements", "Classements"),
    ("Terrain", "Terrain"),
    ("Forme", "Forme"),
    ("Stats de match / événements", "Stats de match /\névénements"),
    ("Suivi des positions", "Suivi des\npositions"),
    ("Autres paramètres", "Autres"),
]
SORTIES = [("Résultat (1N2)", "Résultat (1N2)"), ("Score", "Score"), ("Déroulé", "Déroulé")]
METRIQUES = [
    ("Accuracy", "Accuracy"),
    ("Brier score", "Brier score"),
    ("Log-loss", "Log-loss"),
    ("RPS", "RPS"),
    ("Kolmogorov-Smirnov", "Kolmogorov-Smirnov"),
]
GROUPES_AUTRES = [
    "Classification",
    "Rentabilité des paris",
    "Erreur et corrélation",
    "Ajustement et vraisemblance",
    "Tests de comparaison",
    "Calibration détaillée",
    "Autre",
]
COMPETITIONS = [
    ("Angleterre", "Angleterre"),
    ("Espagne", "Espagne"),
    ("Italie", "Italie"),
    ("Allemagne", "Allemagne"),
    ("France", "France"),
    ("Belgique", "Belgique"),
    ("Portugal", "Portugal"),
    ("Ligue des champions", "Ligue des champions"),
    ("Ligue Europa", "Ligue Europa"),
    ("Coupe du Monde", "Coupe du Monde"),
    ("EURO", "EURO"),
    ("Copa América", "Copa América"),
]

# Retire du nom de forum le volume, le numéro ou l'article entre parenthèses finales.
MOTIF_VOLUME = re.compile(
    r"\s*\((vol\.|numéro spécial|LNCS|ACM SIGKDD|Soft Computing Journal|\d+\(\d+\))[^()]*(\([^()]*\))?[^()]*\)\s*$"
)


def lire(chemin):
    wb = openpyxl.load_workbook(chemin, data_only=True, read_only=True)
    ws = wb["Extraction"]
    lignes = list(ws.iter_rows(values_only=True))
    entetes = list(lignes[1])
    etudes = [dict(zip(entetes, l)) for l in lignes[2:] if l[0]]
    gardees = [e for e in etudes if not str(e["Validation Romain"] or "").lower().startswith("exclu")]
    ecartees = [e["ID"] for e in etudes if e not in gardees]
    return gardees, ecartees


def oui(e, col):
    return str(e[col]).strip().lower() == "oui"


def decompte(etudes, colonnes):
    """Une ligne par colonne : oui, non, non trouvé, non applicable, vide."""
    res = []
    for col, _ in colonnes:
        c = Counter(str(e[col]).strip().lower() if e[col] is not None else "vide" for e in etudes)
        res.append(
            {
                "categorie": col,
                "oui": c.get("oui", 0),
                "non": c.get("non", 0),
                "non trouvé": c.get("non trouvé", 0),
                "non applicable": c.get("non applicable", 0),
                "vide": c.get("vide", 0),
            }
        )
    return res


def ecrire_csv(chemin, lignes, champs=None):
    champs = champs or list(lignes[0].keys())
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(lignes)


def style_axes(ax):
    for cote in ("top", "right", "left"):
        ax.spines[cote].set_visible(False)
    ax.spines["bottom"].set_color(TEXTE_2)
    ax.tick_params(colors=TEXTE, length=0)
    ax.yaxis.grid(True, color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def barres(etiquettes, valeurs, titre, chemin, n, horizontal=False, note=None, rotation=0):
    hauteur = max(2.6, 0.42 * len(etiquettes) + 1.0) if horizontal else 3.2
    fig, ax = plt.subplots(figsize=(6.3, hauteur))
    if horizontal:
        pos = range(len(etiquettes))[::-1]
        ax.barh(list(pos), valeurs, color=BLEU, height=0.6)
        ax.set_yticks(list(pos))
        ax.set_yticklabels(etiquettes)
        for p, v in zip(pos, valeurs):
            ax.text(v + max(valeurs + [1]) * 0.01, p, str(v), va="center", color=TEXTE, fontsize=9)
        for cote in ("top", "right", "bottom"):
            ax.spines[cote].set_visible(False)
        ax.spines["left"].set_color(TEXTE_2)
        ax.tick_params(colors=TEXTE, length=0)
        ax.set_xticks([])
        ax.set_xlim(0, max(valeurs + [1]) * 1.12)
    else:
        ax.bar(range(len(etiquettes)), valeurs, color=BLEU, width=0.6)
        ax.set_xticks(range(len(etiquettes)))
        ax.set_xticklabels(etiquettes, fontsize=9, rotation=rotation)
        for p, v in enumerate(valeurs):
            if v:
                ax.text(p, v + 0.2, str(v), ha="center", va="bottom", color=TEXTE, fontsize=9)
        style_axes(ax)
        ax.set_ylabel("Nombre d'études", color=TEXTE_2)
        ax.set_ylim(0, max(valeurs + [1]) * 1.15)
    fig.suptitle(f"{titre} (n = {n})", color=TEXTE, fontsize=11, x=0.01, ha="left")
    if note:
        fig.text(0.01, 0.01, note, color=TEXTE_2, fontsize=8, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.05 if note else 0, 1, 1))
    for ext in ("pdf", "png"):
        fig.savefig(f"{chemin}.{ext}", dpi=200)
    plt.close(fig)


def bulles(matrice, lignes, colonnes, chemin, n):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    vmax = max(max(r) for r in matrice) or 1
    for i, r in enumerate(matrice):
        for j, v in enumerate(r):
            if v:
                ax.scatter(j, i, s=1400 * v / vmax + 60, color=BLEU, alpha=0.85,
                           edgecolors="white", linewidths=2)
                ax.text(j, i, str(v), ha="center", va="center", fontsize=9,
                        color="white" if v / vmax > 0.25 else TEXTE)
    ax.set_xticks(range(len(colonnes)))
    ax.set_xticklabels(colonnes, fontsize=8.5)
    ax.set_yticks(range(len(lignes)))
    ax.set_yticklabels(lignes, fontsize=9)
    ax.set_xlim(-0.6, len(colonnes) - 0.4)
    ax.set_ylim(len(lignes) - 0.5, -0.5)
    for cote in ("top", "right", "left", "bottom"):
        ax.spines[cote].set_visible(False)
    ax.tick_params(colors=TEXTE, length=0)
    ax.set_xticks([x - 0.5 for x in range(1, len(colonnes))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(lignes))], minor=True)
    ax.grid(which="minor", color=GRILLE, linewidth=0.8)
    ax.tick_params(which="both", length=0)
    ax.set_title(f"Familles de modèles × paramètres d'entrée (n = {n})", color=TEXTE,
                 fontsize=11, loc="left")
    fig.text(0.01, 0.01, "Une étude peut apparaître dans plusieurs cases. Un hybride compte dans chaque famille.",
             color=TEXTE_2, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    for ext in ("pdf", "png"):
        fig.savefig(f"{chemin}.{ext}", dpi=200)
    plt.close(fig)


def main(classeur, sortie):
    sortie = Path(sortie)
    (sortie / "effectifs").mkdir(parents=True, exist_ok=True)
    (sortie / "figures").mkdir(parents=True, exist_ok=True)
    E, F = sortie / "effectifs", sortie / "figures"

    etudes, ecartees = lire(classeur)
    n = len(etudes)
    print(f"{n} études gardées ; écartées : {', '.join(ecartees) or 'aucune'}")

    # SQ1 années
    annees = Counter(int(e["SQ1 Année"]) for e in etudes)
    plage = list(range(min(annees), max(annees) + 1))
    ecrire_csv(E / "sq1_annees.csv", [{"annee": a, "etudes": annees.get(a, 0)} for a in plage])
    barres([str(a) for a in plage], [annees.get(a, 0) for a in plage], "Études par année de publication",
           F / "sq1_annees", n, rotation=45,
           note="Les études antérieures à 2016 ont été gardées par l'exception N = 2 (critère I4).")

    # SQ1 type de forum, type d'article, forums
    types = Counter(e["SQ1 Type de forum"] for e in etudes)
    ecrire_csv(E / "sq1_type_forum.csv", [{"type": k, "etudes": v} for k, v in types.most_common()])
    articles = Counter(str(e["SQ1 Type d'article"]).split(" (")[0] for e in etudes)
    ecrire_csv(E / "sq1_type_article.csv", [{"type": k, "etudes": v} for k, v in articles.most_common()])
    forums = Counter(MOTIF_VOLUME.sub("", str(e["SQ1 Nom du forum"])).strip() for e in etudes)
    ecrire_csv(E / "sq1_forums.csv",
               [{"forum": k, "etudes": v} for k, v in sorted(forums.items(), key=lambda x: (-x[1], x[0]))])
    rec = [(k, v) for k, v in sorted(forums.items(), key=lambda x: (-x[1], x[0])) if v >= 2]
    if rec:
        barres([k for k, _ in rec], [v for _, v in rec], "Forums avec au moins 2 études",
               F / "sq1_forums_recurrents", n, horizontal=True,
               note=f"{len(forums)} forums distincts, dont {sum(1 for v in forums.values() if v == 1)} n'apparaissent qu'une fois.")

    # SQ2 familles et hybrides
    d = decompte(etudes, FAMILLES)
    nb_fam = Counter(sum(oui(e, c) for c, _ in FAMILLES) for e in etudes)
    hybrides = [e["ID"] for e in etudes if sum(oui(e, c) for c, _ in FAMILLES) >= 2]
    ecrire_csv(E / "sq2_familles.csv", d)
    ecrire_csv(E / "sq2_nb_familles.csv", [{"nb_familles": k, "etudes": v} for k, v in sorted(nb_fam.items())])
    ecrire_csv(E / "sq2_hybrides.csv",
               [{"ID": e["ID"], "familles": " + ".join(c for c, _ in FAMILLES if oui(e, c))}
                for e in etudes if e["ID"] in hybrides])
    barres([l for _, l in FAMILLES], [r["oui"] for r in d], "Familles de modèles (SQ2)", F / "sq2_familles", n,
           horizontal=True, note=f"{len(hybrides)} études hybrides comptent dans chacune de leurs familles.")

    # SQ3 paramètres
    d = decompte(etudes, PARAMETRES)
    ecrire_csv(E / "sq3_parametres.csv", d)
    barres([l.replace("\n", " ") for _, l in PARAMETRES], [r["oui"] for r in d], "Paramètres d'entrée (SQ3)",
           F / "sq3_parametres", n, horizontal=True,
           note="Une étude peut utiliser plusieurs catégories de paramètres.")

    # SQ5 métriques et calibration
    d = decompte(etudes, METRIQUES)
    def nature_autres(v):
        if v is None:
            return "vide"
        v = str(v).strip().lower()
        return {"aucune": "non", "non trouvé": "non trouvé"}.get(v, "oui")
    autres = Counter(nature_autres(e["Autres métriques (noms)"]) for e in etudes)
    d.append({"categorie": "Autres métriques", "oui": autres.get("oui", 0), "non": autres.get("non", 0),
              "non trouvé": autres.get("non trouvé", 0), "non applicable": 0, "vide": autres.get("vide", 0)})
    d += decompte(etudes, [("Calibration", "Calibration")])
    ecrire_csv(E / "sq5_metriques.csv", d)
    # Groupes des autres métriques (colonne ajoutée le 02/12/2026, 23 h 00)
    groupes = Counter()
    for e in etudes:
        v = str(e["SQ5 Groupes des autres métriques"] or "")
        if v not in ("aucun", "non trouvé", ""):
            groupes.update(g.strip() for g in v.split(";"))
    ecrire_csv(E / "sq5_groupes_autres_metriques.csv",
               [{"groupe": g, "etudes": groupes.get(g, 0)} for g in GROUPES_AUTRES])
    lignes_fig = [(r["categorie"], r["oui"]) for r in d if r["categorie"] not in ("Autres métriques", "Calibration")]
    lignes_fig += [("Autres (divers)" if g == "Autre" else f"Autres ({g.lower()})", groupes.get(g, 0)) for g in GROUPES_AUTRES]
    cal = [r for r in d if r["categorie"] == "Calibration"][0]["oui"]
    principale = Counter(str(e["Métrique principale"]) for e in etudes)
    ecrire_csv(E / "sq5_metrique_principale.csv",
               [{"metrique_principale": k, "etudes": v} for k, v in principale.most_common()])
    barres([k for k, _ in lignes_fig], [v for _, v in lignes_fig], "Métriques d'évaluation (SQ5)",
           F / "sq5_metriques", n, horizontal=True,
           note=f"Une étude peut employer plusieurs métriques. Calibration mesurée dans {cal} études.")

    # SQ6 sorties
    d = decompte(etudes, SORTIES)
    aucune = [e["ID"] for e in etudes if not any(oui(e, c) for c, _ in SORTIES)]
    d.append({"categorie": "Aucune sortie cochée", "oui": len(aucune), "non": n - len(aucune),
              "non trouvé": 0, "non applicable": 0, "vide": 0})
    ecrire_csv(E / "sq6_sorties.csv", d)
    barres([l for _, l in SORTIES], [r["oui"] for r in d[:3]], "Type de sortie évaluée (SQ6)", F / "sq6_sorties", n,
           note=f"Sortie cochée si présentée et évaluée. Aucune sortie cochée pour {', '.join(aucune) or 'aucune étude'}.")

    # Compétitions
    d = decompte(etudes, COMPETITIONS)
    autres_c = [e["ID"] for e in etudes if str(e["Autres compétitions (noms)"]).strip().lower() not in ("aucune", "none")]
    d.append({"categorie": "Autres compétitions", "oui": len(autres_c), "non": n - len(autres_c),
              "non trouvé": 0, "non applicable": 0, "vide": 0})
    ecrire_csv(E / "competitions.csv", d)
    barres([r["categorie"] for r in d], [r["oui"] for r in d], "Compétitions couvertes", F / "competitions", n,
           horizontal=True, note="Une étude peut couvrir plusieurs compétitions.")

    # SQ4 bubble plot
    mat = [[sum(1 for e in etudes if oui(e, f) and oui(e, p)) for p, _ in PARAMETRES] for f, _ in FAMILLES]
    ecrire_csv(E / "sq4_familles_x_parametres.csv",
               [dict({"famille": f}, **{p: mat[i][j] for j, (p, _) in enumerate(PARAMETRES)})
                for i, (f, _) in enumerate(FAMILLES)])
    bulles(mat, [l for _, l in FAMILLES], [l for _, l in PARAMETRES], F / "sq4_bubble_plot", n)

    # Remarques utiles à la discussion
    post = Counter(str(e["Prédiction a posteriori"]) for e in etudes)
    ecrire_csv(E / "remarques_prediction_a_posteriori.csv",
               [{"valeur": k, "etudes": v} for k, v in post.most_common()])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
