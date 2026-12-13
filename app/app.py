from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

TABLES = Path(__file__).resolve().parents[1] / "reports" / "tables"
COULEURS = {"Congo": "darkorange", "Cameroun": "forestgreen", "Gabon": "royalblue", "RDC": "crimson"}
SAPIN = "#0B3B2E"
VERT = "#1F7A4D"
CITRON = "#C8F169"
REVENUS = {"1": "20 % les + pauvres", "2": "Modeste", "3": "Moyen", "4": "Aisé", "5": "20 % les + aisés"}

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.edgecolor": "lightgray",
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": "gainsboro",
    "grid.linewidth": 0.8,
    "text.color": "#0F172A",
    "axes.labelcolor": "#475569",
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "ytick.left": False,
    "legend.frameon": False,
    "font.size": 13,
})

STYLE = f"""
<style>
.bandeau {{background: {SAPIN}; border-radius: 28px; padding: 2.4rem 2.2rem; margin-bottom: 1.5rem;}}
.bandeau .pays {{color: {CITRON}; font-size: 0.85rem; letter-spacing: 0.12em; text-transform: uppercase;}}
.bandeau .titre {{font-family: "Playfair Display", serif; color: white; font-size: 2.8rem; line-height: 1.1; margin: 0.6rem 0 0.9rem;}}
.bandeau .question {{color: #D1FAE5; font-size: 1.1rem; max-width: 40rem;}}
.carte {{background: #F0F7F2; border-radius: 24px; padding: 1.3rem 1.5rem; margin-bottom: 1rem;}}
.carte .libelle {{color: #475569; font-size: 0.9rem; min-height: 2.6em;}}
.carte .chiffre {{font-family: "Playfair Display", serif; color: {SAPIN}; font-size: 2.9rem; line-height: 1.2;}}
.carte .detail {{color: {VERT}; font-weight: 600; min-height: 3.4em;}}
@media (max-width: 640px) {{.bandeau .titre {{font-size: 2.1rem;}} .carte .libelle, .carte .detail {{min-height: 0;}}}}
.carte.solde {{background: {SAPIN}; text-align: center;}}
.carte.solde .libelle, .carte.solde .detail {{color: #D1FAE5; min-height: 0;}}
.carte.solde .chiffre {{color: {CITRON}; font-size: 4rem;}}
.carte.verdict .chiffre {{font-size: 2.4rem; margin: 0.4rem 0;}}
.carte.verdict .detail {{font-size: 1.1rem;}}
</style>
"""


def carte(libelle, chiffre, detail="", classe="carte"):
    st.markdown(
        f'<div class="{classe}"><div class="libelle">{libelle}</div>'
        f'<div class="chiffre">{chiffre}</div><div class="detail">{detail}</div></div>',
        unsafe_allow_html=True,
    )


st.set_page_config(page_title="Le mobile money au Congo", page_icon="📱", layout="wide")
st.markdown(STYLE, unsafe_allow_html=True)

st.sidebar.title("Mobile money au Congo", anchor=False)
page = st.sidebar.radio("Page", ["Accueil", "Évolution", "Qui l'utilise ?", "Mobile money et banque", "Simulateur", "Méthode et limites"], label_visibility="collapsed")

if page == "Accueil":
    st.markdown(
        '<div class="bandeau"><div class="pays">Congo · Cameroun · Gabon · RDC</div>'
        '<div class="titre">Le mobile money au Congo</div>'
        "<div class=\"question\">Comment le mobile money progresse-t-il au Congo par rapport au Cameroun, au Gabon et à la RDC, et qui l'utilise ?</div></div>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        carte("Adultes du Congo avec du mobile money en 2024", "51,6 %", "↑ 45 points de plus qu'en 2017")
    with c2:
        carte("Utilisateurs congolais du mobile money sans compte en banque", "79 %", "Pour eux, c'est leur seul compte")
    with c3:
        carte("Chances d'avoir du mobile money avec des études secondaires", "× 2,7", "À profil égal")
    st.write("Cette application présente mon analyse des données du Global Findex 2025 de la Banque mondiale. Utilisez le menu à gauche pour voir l'évolution depuis 2011, le profil des utilisateurs, le lien avec la banque, et pour tester le modèle.")
    st.caption("Source : Global Findex 2025, Banque mondiale. Pourcentages pondérés.")

elif page == "Évolution":
    st.title("Évolution du mobile money et de la banque", anchor=False)
    evo = pd.read_csv(TABLES / "evolution.csv")
    indicateur = st.segmented_control("Indicateur", ["Mobile money", "Banque"], default="Mobile money", label_visibility="collapsed") or "Mobile money"
    fig, ax = plt.subplots(figsize=(7, 4))
    for pays, couleur in COULEURS.items():
        g = evo[evo["pays"] == pays].dropna(subset=[indicateur])
        epaisseur = 3.5 if pays == "Congo" else 1.8
        ax.plot(g["annee"], g[indicateur], marker="o", color=couleur, label=pays, linewidth=epaisseur)
        if pays == "Congo":
            fin = g.iloc[-1]
            ax.annotate(f"{fin[indicateur]:.1f} %".replace(".", ","), (fin["annee"], fin[indicateur]), xytext=(8, 0), textcoords="offset points", va="center", color=couleur, fontweight="bold")
    ax.set_ylabel("% des adultes (15 ans et plus)")
    ax.set_ylim(0, 100)
    ax.set_xticks([2011, 2014, 2017, 2021, 2024])
    ax.legend(loc="upper left", ncol=4)
    st.pyplot(fig)
    st.caption("Source : Global Findex 2025, Banque mondiale. Pour la RDC, l'enquête de 2021 a eu lieu en 2022.")

elif page == "Qui l'utilise ?":
    st.title("Qui utilise le mobile money en 2024 ?", anchor=False)
    qui = pd.read_csv(TABLES / "qui_utilise.csv", dtype={"categorie": str})
    c1, c2 = st.columns(2)
    pays = c1.selectbox("Pays", list(COULEURS))
    critere = c2.selectbox("Critère", qui["critere"].unique())
    g = qui[(qui["pays"] == pays) & (qui["critere"] == critere)].copy()
    if critere.startswith("Revenu"):
        g["categorie"] = g["categorie"].replace(REVENUS)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(g["categorie"], g["part"], color=COULEURS[pays], width=0.5)
    for x, y in zip(g["categorie"], g["part"]):
        ax.text(x, y + 2, f"{y:.0f} %", ha="center", fontweight="bold")
    ax.set_ylabel("% ayant un compte mobile money")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", length=0)
    st.pyplot(fig)
    if (g["n"] < 50).any():
        st.warning("Certains groupes comptent moins de 50 personnes interrogées : leur pourcentage est fragile.")
    st.caption("Pourcentages pondérés. Quintile 1 = 20 % les plus pauvres du pays, 5 = 20 % les plus riches.")

elif page == "Mobile money et banque":
    st.title("Mobile money, banque, ou les deux ?", anchor=False)
    types = pd.read_csv(TABLES / "types_comptes.csv")
    tableau = types.pivot(index="pays", columns="type_compte", values="part").loc[["RDC", "Gabon", "Cameroun", "Congo"], ["Mobile money seul", "Les deux", "Banque seule", "Aucun"]]
    fig, ax = plt.subplots(figsize=(7, 4))
    tableau.plot.barh(stacked=True, color=["darkorange", "mediumorchid", "teal", "lightgray"], width=0.6, ax=ax)
    for morceau, texte in zip(ax.containers, ["white", "white", "white", "black"]):
        ax.bar_label(morceau, fmt="%.0f %%", label_type="center", color=texte, fontsize=11)
    ax.set_xlabel("% des adultes (15 ans et plus)")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.grid(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    st.pyplot(fig)
    st.write("Dans les quatre pays, la plupart des utilisateurs de mobile money n'ont pas de compte en banque : entre 7 et 8 sur 10, et même 79 % au Congo. Pour eux, le mobile money n'est pas un complément de la banque, c'est leur seul compte.")
    st.caption("Pourcentages pondérés, 2024. Source : Global Findex 2025, Banque mondiale.")

elif page == "Simulateur":
    st.title("Quelle chance d'avoir du mobile money ?", anchor=False)
    st.write("Décrivez une personne en répondant aux questions, puis regardez ce que le modèle prévoit.")
    coefs = pd.read_csv(TABLES / "modele_coefficients.csv", index_col=0)["coef"]
    revenus = {"Parmi les 20 % les plus pauvres": "1", "Modeste": "2", "Moyen": "3", "Aisé": "4", "Parmi les 20 % les plus aisés": "5"}
    with st.form("questionnaire"):
        age = st.selectbox("1. Quel âge a la personne ?", ["15-24", "25-34", "35-44", "45-54", "55-64", "65+"])
        sexe = st.radio("2. Est-ce une femme ou un homme ?", ["Femme", "Homme"], horizontal=True)
        etudes = st.radio("3. Quel est son niveau d'études ?", ["Primaire ou moins", "Secondaire et plus"], horizontal=True)
        choix_revenu = st.selectbox("4. Quel est son revenu, par rapport aux autres habitants du pays ?", list(revenus))
        milieu = st.radio("5. Vit-elle en ville ou à la campagne ?", ["Rural", "Urbain"], horizontal=True)
        pays = st.selectbox("6. Dans quel pays vit-elle ?", list(COULEURS))
        valide = st.form_submit_button("Voir le résultat", type="primary", width="stretch")
    if valide:
        noms_findex = {"Congo": "Congo, Rep.", "Cameroun": "Cameroon", "Gabon": "Gabon", "RDC": "Congo, Dem. Rep."}
        colonnes = [f"sexe_{sexe}", f"tranche_age_{age}", f"educ_groupe_{etudes}", f"inc_q_{revenus[choix_revenu]}", f"urbanicity_{milieu}", f"economy_{noms_findex[pays]}"]
        score = coefs["constante"] + sum(coefs.get(c, 0) for c in colonnes)
        proba = 1 / (1 + np.exp(-score))
        if proba >= 0.70:
            niveau, verdict = "Très probable", "Très probablement, cette personne a du mobile money"
        elif proba >= 0.55:
            niveau, verdict = "Probable", "Probablement, cette personne a du mobile money"
        elif proba >= 0.45:
            niveau, verdict = "Incertain", "Incertain : le modèle ne peut pas trancher"
        elif proba >= 0.30:
            niveau, verdict = "Peu probable", "Probablement, cette personne n'a pas de mobile money"
        else:
            niveau, verdict = "Très peu probable", "Très probablement, cette personne n'a pas de mobile money"
        carte("Selon le modèle…", verdict, f"Avoir du mobile money : {niveau.lower()}", classe="carte solde verdict")
        st.caption("Très probable : 70 % de chances et plus. Probable : de 55 à 70 %. Incertain : de 45 à 55 %. Peu probable : de 30 à 45 %. Très peu probable : moins de 30 %. Estimation d'une régression logistique pondérée (Global Findex 2025). Elle montre un lien avec le profil, pas une cause, et se trompe pour environ une personne sur trois.")

elif page == "Méthode et limites":
    st.markdown((Path(__file__).resolve().parents[1] / "docs" / "methode_et_limites.md").read_text(encoding="utf-8"))

else:
    st.title(page, anchor=False)
