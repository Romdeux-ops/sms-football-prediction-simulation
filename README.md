# Cartographie systématique des modèles de prédiction et de simulation de matchs de football professionnel

Dépôt de reproduction de l'étude cartographique systématique menée par Romain THIERRY
(M1 MIAGE, Université Paris Nanterre, module Recherche et développement, décembre 2026).
Il contient les données de recherche, de filtrage et d'extraction, les requêtes dblp,
le script qui produit les effectifs et les figures du rapport, et la source du diagramme de flux.

Les PDF des articles ne sont pas fournis (droits des éditeurs). Les classeurs donnent
la référence de chaque étude.

## Structure

```
donnees/
  Liste_tracee_dblp_02-12-2026_v3.xlsx        recherche dblp, passes 0 à 4
  Snowballing_iteration1_v10_03-12-2026.xlsx  snowballing (itération 1, OpenAlex), passes 1 à 4
  Extraction_SMS_02-12-2026_v13.xlsx          grille d'extraction des études incluses
requetes_dblp/
  requetes_dblp.csv                           les 14 requêtes, leur nombre de résultats et leur fichier
  bibtex/                                     13 exports BibTeX dblp du 22/11/2026 (291 entrées)
scripts/
  analyse_descriptive.py                      effectifs (CSV) et figures (PDF, PNG)
sortie/
  effectifs/                                  15 fichiers CSV
  figures/                                    8 figures, en PDF et en PNG
latex/
  flux_selection.tex                          diagramme de flux de la sélection (TikZ)
requirements.txt
LICENSE                                       licence MIT du code
```

## Données

Dans `Extraction_SMS`, les en-têtes sont en ligne 2 et les données commencent en ligne 3.
Dans les deux autres classeurs, les en-têtes sont en ligne 1.

- `Liste_tracee_dblp` : onglet « Liste tracée dblp » (une ligne par notice dblp et ses décisions
  de filtrage), onglet « Passe 0 (E7) » (doublons), onglet « Effectifs » (nombres du diagramme de flux).
- `Snowballing_iteration1` : onglets « Itération 1 (28-11) », « Reprises Bunker-Van Roy (30-11) »,
  « D187 backward (30-11) », « Retrouvées (non retriées) » et « Effectifs itération 1 ».
- `Extraction_SMS` : onglet « Extraction », une ligne par étude incluse (50 études) plus la ligne
  de S378, exclue au moment de l'extraction (critère E2) et marquée « exclu E2 » dans la colonne
  « Validation Romain ». L'onglet « Changements de schéma » date les modifications de la grille,
  l'onglet « Conventions » complète la grille.

## Recherche dblp

Requêtes exécutées le 22/11/2026 vers 19 h 40 sur le champ titre, sans filtre. Chacune croise un terme
de sport (« soccer », « football ») et un terme de modèle (Poisson, Markov, machine learning, deep
learning, neural network, gradient boosting, random forest). La recherche par préfixe de dblp
a été vérifiée le même jour, aucune requête n'utilise d'astérisque. Total brut : 291 notices,
qui se recouvrent entre requêtes. « soccer random forest » n'a ramené aucun résultat et n'a donc
pas d'export. Pour les 13 autres requêtes, le nombre d'entrées du fichier BibTeX est égal au nombre
affiché par dblp.

## OpenAlex

Les exports dblp ne contiennent pas de résumé. Nous avons donc interrogé l'API OpenAlex
(`https://api.openalex.org`) à trois moments :

- passe 2 (22/11/2026), pour récupérer par DOI les résumés de 142 des 228 notices dblp
  (colonne « Résumé (OpenAlex, 22/11/2026) » de la liste tracée) ;
- snowballing (28/11 et 30/11/2026), pour les références et les citations des sources ainsi que
  les métadonnées des notices (colonnes « Outil et date » et « Résumé (OpenAlex, 28/11/2026) »
  du classeur de snowballing ; la colonne « Outil et date » note le filtre employé, par exemple
  `cites:W4381249209` pour les citations de Van Roy et al. 2023) ;
- passe 3 (01/12/2026), pour vérifier l'accès libre d'un article avant de proposer une exclusion E6,
  par une requête `works/doi:<doi>` dont on lisait les champs `open_access` et `locations`.

Ces appels ont été faits en ligne de commande pendant les sessions de travail. Aucun script
n'a été conservé. Les résultats utilisés sont recopiés dans les classeurs, avec l'outil et la date.
Comme OpenAlex évolue, une nouvelle interrogation peut donner des résultats un peu différents.

## Reproduire les effectifs et les figures

Testé avec Python 3.13, openpyxl 3.1.5 et matplotlib 3.11.2.

```
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python scripts/analyse_descriptive.py donnees/Extraction_SMS_02-12-2026_v13.xlsx sortie
```

Le script écarte les lignes dont la colonne « Validation Romain » commence par « exclu »
(il affiche `50 études gardées ; écartées : S378`), puis écrit les CSV dans `sortie/effectifs`
et les figures dans `sortie/figures`.

Conventions de comptage :

- une case oui/non compte seulement si elle vaut « oui » ;
- « non trouvé » et « non applicable » sont comptés à part dans les CSV ;
- une étude peut compter dans plusieurs catégories (familles, paramètres, métriques, sorties, compétitions) ;
- une étude hybride (au moins deux familles cochées) compte dans chacune de ses familles.

## Diagramme de flux

`latex/flux_selection.tex` s'inclut dans une figure avec `\input{flux_selection}`.
Préambule requis :

```latex
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,calc,babel}
```

La bibliothèque `babel` de TikZ évite le conflit entre babel-french et les caractères « ; » et « : ».

## Licence

- Code (`scripts/`, `latex/`) : licence MIT, voir `LICENSE`.
- Données produites pour cette étude (classeurs de `donnees/`, `requetes_dblp/requetes_dblp.csv`,
  `sortie/`) : licence Creative Commons Attribution 4.0 International (CC BY 4.0),
  https://creativecommons.org/licenses/by/4.0/deed.fr

Les titres, résumés et métadonnées bibliographiques repris de dblp et d'OpenAlex, ainsi que les
exports BibTeX de `requetes_dblp/bibtex/`, restent soumis aux conditions de leurs sources.

## Citer

THIERRY, R. (2026). Cartographie systématique des modèles de prédiction et de simulation de matchs
de football professionnel. Rapport final, M1 MIAGE, module Recherche et développement,
Université Paris Nanterre.
