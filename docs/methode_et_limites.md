# Méthode et limites

## Les données

J'utilise les microdonnées du Global Findex 2025 de la Banque mondiale : une enquête menée en 2024 auprès d'environ 1 000 adultes de 15 ans et plus dans chacun des quatre pays. Pour l'évolution depuis 2011, j'utilise la base agrégée publiée avec la même édition. Les réponses individuelles ne sont pas publiées dans ce dépôt, seuls mes résultats le sont.

## Les calculs

Tous les pourcentages sont pondérés avec le poids d'enquête. Sans lui, l'échantillon surestime le mobile money de 5 à 14 points selon le pays. Avec lui, je retrouve les chiffres publiés par la Banque mondiale.

Le modèle est une régression logistique pondérée qui devine si une personne a du mobile money à partir de son sexe, son âge, ses études, son revenu, son milieu et son pays. Testé sur un quart des personnes qu'il n'avait pas vues, il a raison dans 67,5 % des cas, contre 51,4 % pour un modèle qui répondrait toujours la même chose (AUC de 0,73). J'ai mesuré l'incertitude de chaque résultat avec 1 000 tirages au hasard (bootstrap).

## Ce que mes données ne permettent pas de dire

Avec 1 000 personnes par pays, certains groupes sont petits. Le Congo ne compte par exemple que 12 diplômés du supérieur : j'ai donc regroupé « secondaire et plus », et retiré les 14 personnes dont le niveau d'études n'était pas renseigné.

Le revenu est mesuré par rapport aux autres habitants du même pays. Les 20 % les plus aisés de la RDC ne sont pas comparables à ceux du Gabon.

Le milieu urbain ou rural suit une définition internationale fondée sur la densité de population, pas les chiffres officiels des pays. Je m'en sers seulement pour comparer les deux milieux.

En RDC, l'échantillon brut compte beaucoup de diplômés. La pondération corrige en grande partie, mais je ne peux pas exclure un défaut de couverture.

La question sur l'envie d'ouvrir un compte en banque n'a été posée qu'aux utilisateurs de mobile money. Je ne sais donc rien des personnes qui n'ont ni l'un ni l'autre, et les raisons de ne pas avoir de compte n'ont pas été demandées dans ces quatre pays.

Les enquêtes interrogent des personnes différentes à chaque vague, espacées de trois ou quatre ans (en RDC, 2022 au lieu de 2021). Elles décrivent une évolution, mais ne permettent pas de prévoir l'avenir.

Mes intervalles de confiance ignorent l'organisation du sondage par zones. Ils sont donc probablement un peu trop étroits.

Enfin, mes résultats montrent des liens, pas des causes : avoir fait des études est lié au mobile money, mais rien ne prouve que ce soient les études qui le font adopter.