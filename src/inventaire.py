"""Phase 2 : description de l'état initial des fichiers bruts, sans les modifier.

Usage :
    python src/inventaire.py data/raw/<fichier>          # un fichier
    python src/inventaire.py                             # tous les fichiers de data/raw

Sortie : un rapport Markdown par fichier, reports/inventaire_<fichier>.md, avec le nombre de lignes
et de colonnes, les types, les valeurs manquantes et les répondants par pays et par année.
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DOSSIER_BRUT, RACINE  # noqa: E402

EXTENSIONS = {".csv", ".dta", ".sav", ".xlsx", ".xls"}


def lire_brut(chemin: Path) -> pd.DataFrame:
    """Lit un fichier brut selon son extension, en gardant les codes numériques d'origine."""
    ext = chemin.suffix.lower()
    if ext == ".csv":
        # utf-8-sig retire l'éventuel BOM en tête de fichier (sinon « year » devient « \ufeffyear ») ;
        # latin-1 en secours pour les exports Windows.
        try:
            return pd.read_csv(chemin, low_memory=False, encoding="utf-8-sig")
        except UnicodeDecodeError:
            return pd.read_csv(chemin, low_memory=False, encoding="latin-1")
    if ext == ".dta":
        return pd.read_stata(chemin, convert_categoricals=False)
    if ext == ".sav":
        import pyreadstat
        df, _ = pyreadstat.read_sav(chemin)
        return df
    if ext in {".xlsx", ".xls"}:
        return pd.read_excel(chemin)
    raise ValueError(f"Extension non prise en charge : {ext}")


def inventaire(chemin: Path) -> str:
    df = lire_brut(chemin)
    lignes = [f"# Inventaire : `{chemin.name}`", ""]
    lignes.append(f"- Lignes : **{len(df):,}**".replace(",", " "))
    lignes.append(f"- Colonnes : **{df.shape[1]}**")
    lignes.append(f"- Lignes entièrement dupliquées : **{df.duplicated().sum()}**")
    total_manquants = int(df.isna().sum().sum())
    lignes.append(f"- Cellules vides : **{total_manquants:,}** "
                  f"({total_manquants / df.size:.1%} du tableau)".replace(",", " "))
    lignes.append("")

    for col, titre in [("economy", "Répondants par pays"), ("year", "Répondants par année")]:
        if col in df.columns:
            lignes += [f"## {titre}", "", df[col].value_counts().sort_index().to_markdown(), ""]

    resume = pd.DataFrame({
        "type": df.dtypes.astype(str),
        "manquants": df.isna().sum(),
        "% manquants": (df.isna().mean() * 100).round(1),
        "valeurs distinctes": df.nunique(),
    })
    lignes += ["## Colonnes", "", resume.to_markdown(), ""]
    return "\n".join(lignes)


def fichiers_bruts() -> list[Path]:
    """Fichiers de données de data/raw, sous-dossiers compris (structure d'origine des téléchargements)."""
    return sorted(p for p in DOSSIER_BRUT.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONS)


def nom_rapport(chemin: Path) -> str:
    """Nom de rapport sans espaces ni virgules (ex. « Congo, Rep. » -> « Congo_Rep »)."""
    return re.sub(r"[^0-9A-Za-z]+", "_", chemin.stem).strip("_")


def main(arguments: list[str]) -> None:
    fichiers = [Path(a) for a in arguments] or fichiers_bruts()
    if not fichiers:
        print("Aucun fichier brut dans data/raw (sources listées dans data/raw/README.md).")
        return
    for chemin in fichiers:
        rapport = inventaire(chemin)
        sortie = RACINE / "reports" / f"inventaire_{nom_rapport(chemin)}.md"
        sortie.write_text(rapport, encoding="utf-8")
        print(f"Inventaire écrit : {sortie.relative_to(RACINE)}")


if __name__ == "__main__":
    main(sys.argv[1:])
