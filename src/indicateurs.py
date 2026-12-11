"""Phase 4 : indicateurs pondérés et premiers graphiques.

Usage : python src/indicateurs.py   (à partir du fichier produit par src/nettoyage.py)

Chaque graphique répond à une question écrite à l'avance (voir QUESTIONS).
Les pourcentages utilisent le poids d'enquête `poids` : sans lui, l'échantillon ne représente pas
la population adulte. L'intervalle de confiance à 95 % utilise l'effectif efficace de Kish ;
il ignore le plan de sondage (grappes, strates), donc il est un peu trop étroit.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (DOSSIER_FIGURES, DOSSIER_PROPRE, DOSSIER_TABLES,  # noqa: E402
                    EFFECTIF_MINIMUM)

QUESTIONS = {
    "q1_progression": "Quelle part des adultes a un compte mobile money, par pays et par enquête ?",
    "q2_revenu": "L'usage du mobile money suit-il une cloche selon le revenu, "
                 "et la banque prend-elle le relais en haut ?",
    "q3_profils": "Quels groupes restent le plus exclus du mobile money ?",
}
INDICATEURS = {"mobile_money": "Mobile money", "compte_banque": "Compte en banque", "carte": "Carte"}
GROUPES = ["femme", "tranche_age", "education", "quintile_revenu", "zone"]


def part_ponderee(g: pd.DataFrame, var: str) -> pd.Series:
    g = g.dropna(subset=[var, "poids"])
    w, y = g["poids"].to_numpy(), g[var].to_numpy()
    if len(g) == 0 or w.sum() == 0:
        return pd.Series({"part": np.nan, "ic_bas": np.nan, "ic_haut": np.nan, "n": 0})
    p = np.average(y, weights=w)
    n_eff = w.sum() ** 2 / (w ** 2).sum()
    marge = 1.96 * np.sqrt(p * (1 - p) / n_eff)
    return pd.Series({"part": p, "ic_bas": max(p - marge, 0), "ic_haut": min(p + marge, 1),
                      "n": len(g)})


def tableau(df: pd.DataFrame, par: list[str], var: str) -> pd.DataFrame:
    t = (df.groupby(par, observed=True)[["poids", var]]
         .apply(part_ponderee, var=var).reset_index())
    t["indicateur"] = var
    t["fragile"] = t["n"] < EFFECTIF_MINIMUM
    return t


def figure_progression(df: pd.DataFrame) -> pd.DataFrame:
    t = tableau(df, ["pays", "annee"], "mobile_money")
    fig, ax = plt.subplots(figsize=(7, 4))
    for pays, g in t.groupby("pays"):
        ax.errorbar(g["annee"], g["part"] * 100, marker="o", label=pays,
                    yerr=[(g["part"] - g["ic_bas"]) * 100, (g["ic_haut"] - g["part"]) * 100],
                    capsize=3)
    ax.set(title=QUESTIONS["q1_progression"], ylabel="% des adultes (15 ans et +)", ylim=(0, 100))
    ax.title.set_fontsize(9)
    ax.legend()
    fig.tight_layout()
    fig.savefig(DOSSIER_FIGURES / "q1_progression.png", dpi=150)
    plt.close(fig)
    return t


def figure_revenu(df: pd.DataFrame) -> pd.DataFrame:
    """Test de l'hypothèse en cloche : mobile money, compte en banque et carte par quintile."""
    t = pd.concat([tableau(df, ["pays", "annee", "quintile_revenu_code"], v) for v in INDICATEURS])
    derniere = t["annee"].max()
    t_fig = t[t["annee"] == derniere]
    pays_liste = sorted(t_fig["pays"].unique())
    fig, axes = plt.subplots(1, len(pays_liste), figsize=(4 * len(pays_liste), 4), sharey=True,
                             squeeze=False)
    for ax, pays in zip(axes[0], pays_liste):
        for var, nom in INDICATEURS.items():
            g = t_fig[(t_fig["pays"] == pays) & (t_fig["indicateur"] == var)]
            ax.errorbar(g["quintile_revenu_code"], g["part"] * 100, marker="o", label=nom,
                        yerr=[(g["part"] - g["ic_bas"]) * 100, (g["ic_haut"] - g["part"]) * 100],
                        capsize=3)
        ax.set(title=f"{pays}, {derniere}", xlabel="Quintile de revenu (1 = plus pauvres)",
               xticks=[1, 2, 3, 4, 5], ylim=(0, 100))
    axes[0][0].set_ylabel("% des adultes")
    axes[0][0].legend(fontsize=8)
    fig.suptitle(QUESTIONS["q2_revenu"], fontsize=9)
    fig.tight_layout()
    fig.savefig(DOSSIER_FIGURES / "q2_revenu.png", dpi=150)
    plt.close(fig)
    return t


def verdict_cloche(t: pd.DataFrame) -> pd.DataFrame:
    """Compare le quintile le plus riche (Q5) au pic des quintiles 2 à 4, pour le mobile money.

    Cloche plausible si Q5 est nettement sous le pic (intervalles qui ne se chevauchent pas).
    Test volontairement simple ; une version plus fine, avec un terme quadratique dans la régression,
    est prévue en phase 5.
    """
    lignes = []
    mm = t[t["indicateur"] == "mobile_money"]
    for (pays, annee), g in mm.groupby(["pays", "annee"]):
        g = g.set_index("quintile_revenu_code")
        if not {2, 3, 4, 5} <= set(g.index):
            continue
        pic = g.loc[[2, 3, 4], "part"].idxmax()
        ecart = g.loc[5, "part"] - g.loc[pic, "part"]
        nette = g.loc[5, "ic_haut"] < g.loc[pic, "ic_bas"]
        lignes.append({"pays": pays, "annee": annee, "quintile_pic": pic,
                       "part_pic": g.loc[pic, "part"], "part_Q5": g.loc[5, "part"],
                       "ecart_Q5_moins_pic": ecart,
                       "verdict": "baisse nette en haut (cloche)" if nette else
                       ("baisse non significative" if ecart < 0 else "pas de baisse en haut")})
    return pd.DataFrame(lignes)


def figure_profils(df: pd.DataFrame) -> pd.DataFrame:
    derniere = df["annee"].max()
    d = df[df["annee"] == derniere]
    t = pd.concat([tableau(d, ["pays", grp], "mobile_money").rename(columns={grp: "modalite"})
                   .assign(groupe=grp) for grp in GROUPES])
    congo = t[t["pays"] == "Congo (Rép.)"]
    if not congo.empty:
        fig, ax = plt.subplots(figsize=(7, 5))
        etiquettes = congo["groupe"] + " : " + congo["modalite"].astype(str)
        couleurs = np.where(congo["fragile"], "#bbbbbb", "#2a6f97")
        ax.barh(etiquettes, congo["part"] * 100, color=couleurs,
                xerr=[(congo["part"] - congo["ic_bas"]) * 100,
                      (congo["ic_haut"] - congo["part"]) * 100])
        ax.set(title=f"{QUESTIONS['q3_profils']}\nCongo (Rép.), {derniere} "
                     f"(gris : moins de {EFFECTIF_MINIMUM} répondants)",
               xlabel="% avec un compte mobile money", xlim=(0, 100))
        ax.title.set_fontsize(9)
        ax.invert_yaxis()
        fig.tight_layout()
        fig.savefig(DOSSIER_FIGURES / "q3_profils_congo.png", dpi=150)
        plt.close(fig)
    return t


def main() -> None:
    df = pd.read_csv(DOSSIER_PROPRE / "findex_micro.csv")
    df["tranche_age"] = pd.Categorical(df["tranche_age"], ordered=True,
                                       categories=["15-24", "25-34", "35-44", "45-54", "55-64", "65+"])
    for d in (DOSSIER_TABLES, DOSSIER_FIGURES):
        d.mkdir(parents=True, exist_ok=True)
    figure_progression(df).to_csv(DOSSIER_TABLES / "q1_progression.csv", index=False)
    t_rev = figure_revenu(df)
    t_rev.to_csv(DOSSIER_TABLES / "q2_revenu.csv", index=False)
    v = verdict_cloche(t_rev)
    v.to_csv(DOSSIER_TABLES / "q2_verdict_cloche.csv", index=False)
    figure_profils(df).to_csv(DOSSIER_TABLES / "q3_profils.csv", index=False)
    print("Hypothèse en cloche :\n", v.round(3).to_string(index=False))
    print(f"Tableaux dans {DOSSIER_TABLES}, graphiques dans {DOSSIER_FIGURES}")


if __name__ == "__main__":
    main()
