"""Construit l'historique de plusieurs parties et compare une partie à la moyenne personnelle."""

from statistics import mean, pstdev

from api.riot_client import RiotClient
from stats import compute_all
from stats.context import MatchContext

# Nombre minimum de parties nécessaires avant qu'une moyenne personnelle soit
# jugée fiable pour la comparaison (évite de comparer à une moyenne calculée
# sur 1 ou 2 parties).
MIN_SAMPLES = 3


def flatten(stats_by_category: dict) -> dict:
    """Aplati {id_catégorie: {"label":..., "stats": [Stat, ...]}} en {clé: Stat}."""
    flat = {}
    for category in stats_by_category.values():
        for stat in category["stats"]:
            flat[stat.key] = stat
    return flat


def fetch_history(client: RiotClient, puuid: str, count: int = 20, on_progress=None) -> list[dict]:
    """Récupère et calcule les stats des `count` dernières parties (plus récente en premier)."""
    match_ids = client.get_match_ids(puuid, count=count)
    history = []
    for i, match_id in enumerate(match_ids, start=1):
        if on_progress:
            on_progress(i, len(match_ids), match_id)
        match = client.get_match(match_id)
        timeline = client.get_timeline(match_id)
        ctx = MatchContext(match, timeline, puuid)
        history.append({
            "match_id": match_id,
            "ctx": ctx,
            "flat": flatten(compute_all(ctx)),
        })
    return history


def personal_averages(history: list[dict]) -> dict:
    keys = set()
    for entry in history:
        keys.update(entry["flat"].keys())

    averages = {}
    for key in keys:
        stats_for_key = [
            entry["flat"][key] for entry in history
            if key in entry["flat"] and entry["flat"][key].value is not None
        ]
        if not stats_for_key:
            continue
        values = [s.value for s in stats_for_key]
        averages[key] = {
            "mean": mean(values),
            "stdev": pstdev(values) if len(values) > 1 else 0.0,
            "n": len(values),
            "label": stats_for_key[0].label,
            "unit": stats_for_key[0].unit,
        }
    return averages


def compare_to_average(current_flat: dict, averages: dict, min_samples: int = MIN_SAMPLES) -> list[dict]:
    rows = []
    for key, stat in current_flat.items():
        if stat.value is None:
            continue
        avg = averages.get(key)
        if avg is None or avg["n"] < min_samples:
            continue
        delta = stat.value - avg["mean"]
        z = delta / avg["stdev"] if avg["stdev"] > 1e-9 else None
        rows.append({
            "key": key,
            "label": stat.label,
            "unit": stat.unit,
            "current": stat.value,
            "current_display": stat.display,
            "average": avg["mean"],
            "delta": delta,
            "z": z,
            "n": avg["n"],
        })
    return rows


def top_deviations(rows: list[dict], top_n: int = 5) -> list[dict]:
    ranked = [r for r in rows if r["z"] is not None]
    ranked.sort(key=lambda r: abs(r["z"]), reverse=True)
    return ranked[:top_n]
