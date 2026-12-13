
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

TABLES = Path(__file__).resolve().parents[1] / "reports" / "tables"
COULEURS = {"Congo": "darkorange", "Cameroun": "forestgreen", "Gabon": "royalblue", "RDC": "crimson"}
plt.rcParams.update({
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "lightgray",
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": "gainsboro",
    "grid.linewidth": 0.6,
    "text.color": "#0F172A",
    "axes.labelcolor": "#0F172A",
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "legend.frameon": False,
    "font.size": 11,
})

st.set_page_config(page_title="Le mobile money au Congo", layout="wide")

page = st.sidebar.radio("Page", ["Accueil", "Évolution", "Qui l'utilise ?", "Mobile money et banque", "Simulateur", "Méthode et limites"])

if page == "Accueil":
    st.title("Le mobile money au Congo", anchor=False)
    st.write("Comment le mobile money progresse-t-il au Congo par rapport au Cameroun, au Gabon et à la RDC, et qui l'utilise ?")
    c1, c2, c3 = st.columns(3)
    with c1.container(border=True):
        st.caption("Adultes du Congo avec du mobile money en 2024")
        st.markdown("## 51,6 %")
        st.markdown(":green[↑ 45 points de plus qu'en 2017]")
    with c2.container(border=True):
        st.caption("Utilisateurs congolais du mobile money sans compte en banque")
        st.markdown("## 79 %")
        st.markdown(":green[Pour eux, c'est leur seul compte]")
    with c3.container(border=True):
        st.caption("Chances d'avoir du mobile money avec des études secondaires")
        st.markdown("## × 2,7")
        st.markdown(":green[À profil égal]")
    st.write("Cette application présente mon analyse des données du Global Findex 2025 de la Banque mondiale. Utilisez le menu à gauche pour voir l'évolution depuis 2011, le profil des utilisateurs, le lien avec la banque, et pour tester le modèle.")
    st.caption("Source : Global Findex 2025, Banque mondiale. Pourcentages pondérés.")

elif page == "Évolution":
    st.title("Évolution du mobile money et de la banque")
    evo = pd.read_csv(TABLES / "evolution.csv")
    indicateur = st.radio("Indicateur", ["Mobile money", "Banque"], horizontal=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    for pays, couleur in COULEURS.items():
        g = evo[evo["pays"] == pays].dropna(subset=[indicateur])
        ax.plot(g["annee"], g[indicateur], marker="o", color=couleur, label=pays)
    ax.set_ylabel("% des adultes (15 ans et plus)")
    ax.set_ylim(0, 100)
    ax.legend()
    st.pyplot(fig)
    st.caption("Source : Global Findex 2025, Banque mondiale. Pour la RDC, l'enquête de 2021 a eu lieu en 2022.")

elif page == "Qui l'utilise ?":
    st.title("Qui utilise le mobile money en 2024 ?")
    qui = pd.read_csv(TABLES / "qui_utilise.csv", dtype={"categorie": str})
    c1, c2 = st.columns(2)
    pays = c1.selectbox("Pays", list(COULEURS))
    critere = c2.selectbox("Critère", qui["critere"].unique())
    g = qui[(qui["pays"] == pays) & (qui["critere"] == critere)]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(g["categorie"], g["part"], color=COULEURS[pays])
    for x, y in zip(g["categorie"], g["part"]):
        ax.text(x, y + 2, f"{y:.0f} %", ha="center")
    ax.set_ylabel("% ayant un compte mobile money")
    ax.set_ylim(0, 100)
    st.pyplot(fig)
    if (g["n"] < 50).any():
        st.warning("Certains groupes comptent moins de 50 personnes interrogées : leur pourcentage est fragile.")
    st.caption("Pourcentages pondérés. Quintile 1 = 20 % les plus pauvres du pays, 5 = 20 % les plus riches.")
elif page == "Mobile money et banque":
    st.title("Mobile money, banque, ou les deux ?")
    types = pd.read_csv(TABLES / "types_comptes.csv")
    tableau = types.pivot(index="pays", columns="type_compte", values="part")[["Mobile money seul", "Les deux", "Banque seule", "Aucun"]]
    fig, ax = plt.subplots(figsize=(8, 4))
    tableau.plot.barh(stacked=True, color=["darkorange", "mediumorchid", "teal", "lightgray"], ax=ax)
    for morceau in ax.containers:
        ax.bar_label(morceau, fmt="%.0f %%", label_type="center")
    ax.set_xlabel("% des adultes (15 ans et plus)")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=4)
    st.pyplot(fig)
    st.write("Dans les quatre pays, la plupart des utilisateurs de mobile money n'ont pas de compte en banque : entre 7 et 8 sur 10, et même 79 % au Congo. Pour eux, le mobile money n'est pas un complément de la banque, c'est leur seul compte.")
    st.caption("Pourcentages pondérés, 2024. Source : Global Findex 2025, Banque mondiale.")

elif page == "Simulateur":
    st.title("Quelle chance d'avoir du mobile money ?")
    coefs = pd.read_csv(TABLES / "modele_coefficients.csv", index_col=0)["coef"]
    c1, c2 = st.columns(2)
    pays = c1.selectbox("Pays", list(COULEURS))
    age = c1.selectbox("Âge", ["15-24", "25-34", "35-44", "45-54", "55-64", "65+"])
    revenus = {"Parmi les 20 % les plus pauvres": "1", "Modeste": "2", "Moyen": "3", "Aisé": "4", "Parmi les 20 % les plus aisés": "5"}
    choix_revenu = c1.selectbox("Revenu (par rapport aux autres habitants du pays)", list(revenus))
    revenu = revenus[choix_revenu]
    sexe = c2.selectbox("Sexe", ["Femme", "Homme"])
    etudes = c2.selectbox("Études", ["Primaire ou moins", "Secondaire et plus"])
    milieu = c2.selectbox("Milieu", ["Rural", "Urbain"])
    noms_findex = {"Congo": "Congo, Rep.", "Cameroun": "Cameroon", "Gabon": "Gabon", "RDC": "Congo, Dem. Rep."}
    colonnes = [f"sexe_{sexe}", f"tranche_age_{age}", f"educ_groupe_{etudes}", f"inc_q_{revenu}", f"urbanicity_{milieu}", f"economy_{noms_findex[pays]}"]
    score = coefs["constante"] + sum(coefs.get(c, 0) for c in colonnes)
    proba = 1 / (1 + np.exp(-score))
    st.metric("Probabilité d'avoir un compte mobile money", f"{proba:.0%}")
    st.caption("Estimation d'une régression logistique pondérée (Global Findex 2025). Elle montre un lien avec le profil, pas une cause, et se trompe pour environ une personne sur trois.")

elif page == "Méthode et limites":
    st.markdown((Path(__file__).resolve().parents[1] / "docs" / "methode_et_limites.md").read_text(encoding="utf-8"))

else:
    st.title(page)
