"""Transforme une Stat + sa moyenne perso en donnée de jauge pour le front.

Point d'extension pour plus tard : quand on aura des données de rang, on
pourra ajouter une fonction `rank_comparison(stat, rank_entry)` qui renvoie
la même forme de dict (avec "mode": "rank" à la place de "self"). Le
frontend ne lit que ce dict générique (gauge_pct, delta, reference_label...),
donc rien à changer côté HTML/JS pour brancher un futur sélecteur de mode.
"""

from display.cli import format_delta, format_rate
from stats.history import MIN_SAMPLES

# Un z-score au-delà de ±3 (au-delà de 3 écarts-types de ta moyenne perso)
# sature la jauge à 0% ou 100%.
GAUGE_Z_RANGE = 3.0


def self_comparison(stat, avg_entry: dict | None) -> dict | None:
    """mode="self" : jauge basée sur l'écart à MA propre moyenne (z-score)."""
    if stat.value is None or avg_entry is None or avg_entry["n"] < MIN_SAMPLES:
        return None

    delta = stat.value - avg_entry["mean"]
    z = delta / avg_entry["stdev"] if avg_entry["stdev"] > 1e-9 else 0.0
    gauge_pct = max(0.0, min(100.0, (z + GAUGE_Z_RANGE) / (2 * GAUGE_Z_RANGE) * 100))

    # format_rate gère les stats booléennes comme un taux ("Oui dans 21% des
    # parties"), pas comme un Oui/Non tranché : la moyenne d'une série de 0/1
    # n'est pas elle-même un booléen. format_delta fait de même pour l'écart
    # (points de %), au lieu d'un delta décimal illisible ("-0.2 bool").
    average_display = format_rate(avg_entry["mean"], stat.unit)
    delta_display = format_delta(delta, stat.unit)

    return {
        "mode": "self",
        "reference_label": f"Ma moyenne ({avg_entry['n']} parties)",
        "average": avg_entry["mean"],
        "average_display": average_display,
        "n": avg_entry["n"],
        "delta": delta,
        "delta_display": delta_display,
        "z": z,
        "gauge_pct": gauge_pct,
        "direction": "above" if z > 0 else ("below" if z < 0 else "equal"),
    }


def category_score(stats_with_comparison: list[dict]) -> float:
    """Score 0-100 pour un axe du radar : intensité moyenne de l'écart à la
    moyenne perso dans cette catégorie (magnitude, sans jugement bon/mauvais
    puisqu'on n'a pas encore l'info du sens attendu par poste/rôle).
    """
    z_values = [
        s["comparison"]["z"] for s in stats_with_comparison
        if s.get("comparison") is not None
    ]
    if not z_values:
        return 0.0
    avg_abs_z = sum(abs(z) for z in z_values) / len(z_values)
    return max(0.0, min(100.0, avg_abs_z / GAUGE_Z_RANGE * 100))
