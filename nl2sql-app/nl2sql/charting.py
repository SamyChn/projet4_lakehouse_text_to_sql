"""Choix automatique d'un graphique simple a partir du resultat.

Heuristique volontairement simple (la fiche demande "un graphique simple") :
- 1 colonne texte/date + 1 colonne numerique  -> bar chart
- 2 colonnes numeriques                        -> line chart
- sinon                                        -> pas de graphique (tableau seul)
"""
import pandas as pd
from pandas.api.types import is_numeric_dtype


def suggest_chart(df: pd.DataFrame) -> dict | None:
    if df is None or df.empty or df.shape[1] != 2 or len(df) > 50:
        return None

    c0, c1 = df.columns[0], df.columns[1]
    num0, num1 = is_numeric_dtype(df[c0]), is_numeric_dtype(df[c1])

    # Categorie + mesure -> barres
    if not num0 and num1:
        return {"type": "bar", "x": c0, "y": c1}
    if not num1 and num0:
        return {"type": "bar", "x": c1, "y": c0}
    # Deux mesures -> courbe
    if num0 and num1:
        return {"type": "line", "x": c0, "y": c1}
    return None
