"""Construit les structures prêtes à afficher (liste des parties, détail d'une
partie) à partir de l'historique calculé par stats/history.py.
"""

from display.cli import format_number
from stats import CATEGORIES, compute_all
from stats.history import personal_averages
from web.comparison import category_score, self_comparison

CATEGORY_ORDER = [cat_id for cat_id, _, _ in CATEGORIES]


def match_summary(entry: dict) -> dict:
    ctx = entry["ctx"]
    me = ctx.me
    kda_stat = entry["flat"].get("kda_ratio")
    return {
        "match_id": entry["match_id"],
        "champion": me["championName"],
        "position": me.get("teamPosition") or "—",
        "win": me["win"],
        "duration_min": round(ctx.game_duration_s / 60),
        "kda_display": kda_stat.display if kda_stat else "—",
    }


def _stat_to_dict(stat, comparison: dict | None) -> dict:
    return {
        "key": stat.key,
        "label": stat.label,
        "unit": stat.unit,
        "value": stat.value,
        "display": stat.display if stat.display is not None else format_number(stat.value, stat.unit),
        "approx": stat.approx,
        "note": stat.note,
        "comparison": comparison,
    }


def build_match_detail(entry: dict, history: list[dict]) -> dict:
    """Détail complet d'une partie : catégories/stats + jauges (comparaison à
    la moyenne des AUTRES parties de l'historique, jamais la partie elle-même)
    + score radar par catégorie + top des écarts pour l'onglet Overview.
    """
    ctx = entry["ctx"]
    me = ctx.me

    other_games = [e for e in history if e["match_id"] != entry["match_id"]]
    averages = personal_averages(other_games)

    stats_by_category = compute_all(ctx)

    categories = {}
    radar_labels = []
    radar_scores = []
    all_stat_dicts = []

    for cat_id in CATEGORY_ORDER:
        cat = stats_by_category[cat_id]
        stats_with_comparison = [
            {"stat": stat, "comparison": self_comparison(stat, averages.get(stat.key))}
            for stat in cat["stats"]
        ]
        stat_dicts = [_stat_to_dict(sc["stat"], sc["comparison"]) for sc in stats_with_comparison]

        categories[cat_id] = {"label": cat["label"], "stats": stat_dicts}
        all_stat_dicts.extend(stat_dicts)
        radar_labels.append(cat["label"].split(" (")[0])  # libellé court pour l'axe
        radar_scores.append(round(category_score(stats_with_comparison), 1))

    top_deviations = sorted(
        (s for s in all_stat_dicts if s["comparison"] is not None),
        key=lambda s: abs(s["comparison"]["z"]),
        reverse=True,
    )[:5]

    return {
        "match_id": entry["match_id"],
        "champion": me["championName"],
        "position": me.get("teamPosition") or "—",
        "win": me["win"],
        "duration_min": round(ctx.game_duration_s / 60),
        "categories": categories,
        "category_order": CATEGORY_ORDER,
        "radar": {"labels": radar_labels, "scores": radar_scores},
        "top_deviations": top_deviations,
        "n_other_games": len(other_games),
    }
