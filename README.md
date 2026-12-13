# Le mobile money au Congo : qui l'utilise, qui reste exclu ?

**Application en ligne : [mobile-money-afrique-centrale.streamlit.app](https://mobile-money-afrique-centrale.streamlit.app)**

Dans ce projet, je suis le mobile money au Congo-Brazzaville et je le compare à trois voisins : le Cameroun, le Gabon et la RDC. Je suis partie des réponses individuelles de l'enquête Global Findex de la Banque mondiale et j'ai tout fait moi-même : nettoyage, analyse pondérée, modèle de prédiction, puis une application Streamlit qui présente les résultats.

![Page d'accueil de l'application](docs/captures/accueil.png)

## La question

Comment le mobile money progresse-t-il au Congo par rapport au Cameroun, au Gabon et à la RDC, et qui l'utilise ?

Au départ, j'avais une hypothèse : l'usage dessinerait une cloche selon le revenu, avec peu d'utilisateurs chez les plus modestes, un pic au milieu, puis une baisse chez les plus aisés, qui passeraient plutôt par la banque. Je voulais aussi savoir si le mobile money remplace le compte en banque ou s'il le complète.

## Ce que j'ai trouvé

**Le Congo a rattrapé ses voisins en quelques années.** En 2024, 51,6 % des adultes congolais ont un compte mobile money, contre 6 % en 2017. Tout s'est joué entre 2017 et 2021. Le Congo se place désormais derrière le Gabon (61,6 %) et le Cameroun (55,1 %), loin devant la RDC (35,1 %).

**Pour la plupart des utilisateurs, c'est le seul compte.** Au Congo, 79 % des personnes qui ont du mobile money n'ont pas de compte en banque. La proportion est de 70 à 73 % dans les trois autres pays. Le mobile money n'y remplace donc pas la banque : il touche surtout des gens que la banque n'a jamais atteints.

**Les études et le revenu sont les facteurs les plus liés au mobile money.** À profil égal, avoir fait des études secondaires multiplie les chances d'avoir un compte mobile money par 2,7, et sortir des 20 % les plus pauvres les multiplie par 1,8 à 2,2. Les intervalles de confiance se chevauchent : je ne peux pas dire lequel des deux pèse le plus.

**Mon hypothèse de cloche n'est pas confirmée.** Au Cameroun, au Gabon et en RDC, l'usage augmente simplement avec le revenu. Le Congo est le seul pays où il baisse un peu chez les plus aisés, mais cette baisse reste dans la marge d'erreur. Dans le modèle, le revenu fait un saut à la sortie du premier quintile, puis il plafonne.

**La RDC reste en retard, même à profil égal.** Un habitant de la RDC a environ 2,4 fois moins de chances d'avoir du mobile money qu'un Congolais du même âge, sexe, niveau d'études, revenu et milieu (rapport de chances de 0,42). Son retard ne vient donc pas de la composition de sa population, mais de quelque chose que mes données ne mesurent pas.

![Évolution du mobile money depuis 2014](docs/captures/evolution.png)

L'application contient aussi un simulateur : on décrit une personne en six questions et le modèle indique s'il est probable qu'elle ait du mobile money.

![Simulateur de l'application](docs/captures/simulateur.png)

## Les données

J'utilise le **Global Findex 2025** de la Banque mondiale : une enquête menée en 2024 auprès d'environ 1 000 adultes de 15 ans et plus dans chacun des quatre pays. Pour l'évolution de 2011 à 2024, j'utilise la base agrégée publiée avec la même édition.

Les réponses individuelles ne sont pas publiées dans ce dépôt, car la licence de la Banque mondiale demande que chacun les télécharge à la source. Seuls mes résultats agrégés le sont, dans `reports/tables/`.

## Méthode

Tous les pourcentages sont pondérés avec le poids d'enquête. Sans lui, l'échantillon surestime le mobile money de 5 à 14 points selon le pays. Avec lui, je retrouve exactement les chiffres publiés par la Banque mondiale.

Pour mesurer le lien de chaque caractéristique à profil égal, j'ai entraîné une régression logistique pondérée à partir du sexe, de l'âge, des études, du revenu, du milieu et du pays. Testé sur un quart des personnes qu'il n'avait pas vues, le modèle a raison dans 67,5 % des cas, contre 51,4 % pour un modèle qui répondrait toujours la même chose, avec une AUC de 0,73. Le profil explique donc une bonne part de l'usage, mais environ une personne sur trois y échappe. J'ai mesuré l'incertitude de chaque résultat avec 1 000 tirages au hasard (bootstrap).

Les limites de ce travail (petits groupes, revenu mesuré à l'intérieur de chaque pays, définition du milieu urbain, liens et non causes) sont détaillées dans [docs/methode_et_limites.md](docs/methode_et_limites.md).

## Organisation du dépôt

```
app/app.py          application Streamlit (lit seulement les tables de reports/tables/)
notebooks/
  01_nettoyage.ipynb             audit et nettoyage des quatre fichiers bruts
  02_analyse_mobile_money.ipynb  taux par pays, profils, revenu, types de comptes, évolution
  03_analyse_banque.ipynb        mobile money et banque : portrait, souhait d'un compte, épargne
  04_modele.ipynb                régression logistique, évaluation, bootstrap
  05_tables_application.ipynb    export des tables utilisées par l'application
src/nettoyage.py    reproduit le nettoyage du notebook 01 en une seule commande
src/inventaire.py   état initial de chaque fichier brut
reports/figures/    graphiques des notebooks
reports/tables/     résultats agrégés
docs/               méthode et limites, captures de l'application
data/raw/           données brutes (non versionnées)
data/clean/         données nettoyées (non versionnées)
```

## Lancer l'application chez soi

L'application n'a pas besoin des microdonnées : elle lit les tables déjà présentes dans `reports/tables/`. Sous Windows, dans Git Bash, depuis le dossier du projet :

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
streamlit run app/app.py
```

Sous macOS ou Linux, la deuxième ligne devient `source .venv/bin/activate`.

## Refaire l'analyse

Les fichiers se téléchargent sur le catalogue de microdonnées de la Banque mondiale, avec un compte gratuit :

- Congo (Rép.) : https://microdata.worldbank.org/index.php/catalog/7888
- RDC : https://microdata.worldbank.org/index.php/catalog/7887
- Cameroun : https://microdata.worldbank.org/index.php/catalog/7880
- Gabon : https://doi.org/10.48529/581s-ew89
- Base agrégée Global Findex 2025 : https://www.worldbank.org/en/publication/globalfindex

Les dossiers CSV de chaque pays se placent dans `data/raw/` sous leur nom d'origine (par exemple `data/raw/COG_2024_FINDEX_v02_M_CSV/`), avec le fichier `GlobalFindexDatabase2025.csv` de la base agrégée. La commande `python src/nettoyage.py` produit ensuite `data/clean/findex_propre.csv`, et les notebooks se lancent dans l'ordre, de 01 à 05.

## Source

Banque mondiale, *The Global Findex Database 2025*, microdonnées 2024 pour le Congo (Rép.), le Cameroun, le Gabon et la RDC, et base agrégée 2011-2024.
