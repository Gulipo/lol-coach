"""Affichage en ligne de commande."""

import json


def print_raw_match(match: dict) -> None:
    print(json.dumps(match, indent=2, ensure_ascii=False))
    print("-" * 80)


def format_number(value, unit: str) -> str:
    """Formate UNE valeur (une partie précise). Pour "bool", suppose une
    valeur 0/1 franche -> Oui/Non. Pour une MOYENNE sur plusieurs parties
    (un taux, pas un booléen), utiliser format_rate() à la place.
    """
    if value is None:
        return "N/A"
    if unit == "bool":
        return "Oui" if value >= 0.5 else "Non"
    if unit == "%":
        return f"{value:.1f}%"
    if unit == "ratio":
        return f"{value:.2f}"
    number = f"{value:.0f}" if abs(value - round(value)) < 0.05 else f"{value:.1f}"
    return f"{number} {unit}" if unit else number


def format_rate(value, unit: str) -> str:
    """Formate une valeur agrégée (moyenne) sur plusieurs parties. Pour
    "bool", la moyenne d'une série de 0/1 est un taux (ex: "premier sang
    dans 21% des parties"), pas un booléen -> jamais Oui/Non ici.
    """
    if value is None:
        return "N/A"
    if unit == "bool":
        return f"Oui dans {value * 100:.0f}% des parties"
    return format_number(value, unit)


def format_delta(delta, unit: str) -> str:
    if unit == "%":
        return f"{delta:+.1f} pts"
    if unit == "bool":
        return f"{delta * 100:+.1f} pts"
    if unit == "ratio":
        return f"{delta:+.2f}"
    return f"{delta:+.1f} {unit}" if unit else f"{delta:+.1f}"


def print_stats(stats_by_category: dict) -> None:
    for category in stats_by_category.values():
        print(f"\n=== {category['label']} ===")
        for stat in category["stats"]:
            flag = " (≈ approx.)" if stat.approx else ""
            value_text = stat.display if stat.display is not None else format_number(stat.value, stat.unit)
            print(f"  {stat.label}{flag} : {value_text}")
            if stat.note:
                print(f"      -> {stat.note}")


def print_top_deviations(rows: list[dict], match_id: str, n_games: int) -> None:
    print(f"\n=== Écarts les plus marquants vs ta moyenne sur {n_games} parties ===")
    if not rows:
        print("  Pas assez de données pour comparer.")
        return
    for i, row in enumerate(rows, start=1):
        current_text = row["current_display"] or format_number(row["current"], row["unit"])
        avg_text = format_rate(row["average"], row["unit"])
        delta_text = format_delta(row["delta"], row["unit"])
        print(
            f"  {i}. {row['label']} : {current_text}  "
            f"(moyenne sur {row['n']} parties : {avg_text}, écart : {delta_text}, z={row['z']:+.1f})"
        )
