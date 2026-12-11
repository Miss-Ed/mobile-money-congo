# Le mobile money au Congo : qui l'utilise, qui reste exclu ?

Projet de data science de bout en bout : données brutes d'enquête, nettoyage, analyse, modèle et application.

**Avancement :** phase 2, collecte des données.

## La question

Comment le mobile money progresse-t-il au Congo (Brazzaville) par rapport au Cameroun, au Gabon et à la RDC,
et qui l'utilise ?

- **Volet 1, la progression** : part des adultes avec un compte mobile money, d'une enquête à l'autre, comparée aux voisins.
- **Volet 2, les profils** : usage selon l'âge, le genre, le revenu, l'éducation et la zone (urbaine ou rurale).
- **Hypothèse** : l'usage dessine une cloche selon le revenu. Peu d'usage chez les plus modestes, un pic au milieu,
  une baisse chez les plus aisés, qui passent par la banque et la carte.
- **Question complémentaire** : le mobile money remplace-t-il le compte bancaire ou le complète-t-il ?

## Les données

| Source | Rôle |
|---|---|
| Global Findex 2025 et éditions précédentes (Banque mondiale), microdonnées | Base du projet : environ 1 000 adultes interrogés par pays et par édition |
| Base agrégée Global Findex | Point de contrôle : nos pourcentages doivent retrouver les chiffres publiés |
| IMF Financial Access Survey | Agents et comptes mobile money par pays et par an (volet 1) |
| BEAC, HDX | Options, si le temps le permet |

Liens et dates de téléchargement : [`data/raw/README.md`](data/raw/README.md).

## Reproduire l'analyse

```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt

python src/inventaire.py     # phase 2 : état initial de chaque fichier brut -> reports/inventaire_*.md
python src/nettoyage.py      # phase 3 : data/clean/findex_micro.csv + docs/journal_nettoyage.md
python src/indicateurs.py    # phase 4 : tableaux pondérés et graphiques -> reports/
python src/modele.py         # phase 5 : logistique contre forêt aléatoire -> reports/tables/
streamlit run app/app.py     # phase 6 : application
```

Le script `tests/faux_findex.py` génère un faux fichier au format Findex (chiffres inventés),
utile pour tester la chaîne dans une copie du dossier.

## Organisation

```
data/raw/      fichiers originaux, jamais modifiés (non versionnés)
data/clean/    données nettoyées, produites par src/nettoyage.py
notebooks/     exploration
src/           config, inventaire, nettoyage, indicateurs, modèle
app/           application Streamlit
reports/       graphiques, tableaux, inventaires
docs/          journal de nettoyage, méthode et limites
```

## Choix de méthode

- Tous les pourcentages sont **pondérés** par le poids d'enquête (`wgt`).
- Les sous-groupes de moins de 50 répondants sont signalés comme fragiles.
- L'hypothèse en cloche est testée en comparant le quintile le plus riche au pic des quintiles 2 à 4,
  avec intervalles de confiance. Le modèle traite le quintile comme une catégorie pour laisser la cloche possible.
- Le modèle n'utilise que des caractéristiques de la personne, jamais d'autres produits financiers.
- Graine aléatoire fixe (42) et séparation entraînement/test avant tout calcul.

Détails et limites : [`docs/methode_et_limites.md`](docs/methode_et_limites.md).

## Résultats

En cours.

## Sources

- Banque mondiale, *The Global Findex Database 2025*, microdonnées Congo (Rép.) 2024 :
  https://microdata.worldbank.org/index.php/catalog/7888
