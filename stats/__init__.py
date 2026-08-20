from stats import combat, early_game, economy, macro, objectives, survival, vision
from stats.context import MatchContext

# (id stable pour les onglets/URLs, libellé affiché, module de calcul)
CATEGORIES = [
    ("early_game", "Early game (0-15 min)", early_game),
    ("combat", "Combats et impact", combat),
    ("vision", "Vision", vision),
    ("objectives", "Objectifs", objectives),
    ("economy", "Économie et farm", economy),
    ("survival", "Survie", survival),
    ("macro", "Macro", macro),
]


def compute_all(ctx: MatchContext) -> dict:
    """{id: {"label": ..., "stats": [Stat, ...]}} pour chaque catégorie."""
    return {
        cat_id: {"label": label, "stats": module.compute(ctx)}
        for cat_id, label, module in CATEGORIES
    }
