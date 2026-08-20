"""Point d'entrée : récupère les 20 dernières parties, calcule les moyennes
personnelles, et compare la dernière partie à ces moyennes.
"""

import os
import sys

from dotenv import load_dotenv

from api.riot_client import RiotClient
from display.cli import print_stats, print_top_deviations
from stats import compute_all
from stats.history import compare_to_average, fetch_history, personal_averages, top_deviations

sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

HISTORY_SIZE = 20


def main() -> None:
    api_key = os.environ["RIOT_API_KEY"]
    platform = os.environ["RIOT_PLATFORM"]
    game_name = os.environ["RIOT_GAME_NAME"]
    tag_line = os.environ["RIOT_TAG_LINE"]

    client = RiotClient(api_key, platform)
    puuid = client.get_puuid(game_name, tag_line)

    def on_progress(i, total, match_id):
        print(f"  [{i}/{total}] {match_id}")

    print(f"Récupération et calcul des stats sur les {HISTORY_SIZE} dernières parties...")
    history = fetch_history(client, puuid, count=HISTORY_SIZE, on_progress=on_progress)

    current = history[0]
    other_games = history[1:]  # exclut la partie comparée : elle ne doit pas tirer sa propre moyenne
    averages = personal_averages(other_games)

    ctx = current["ctx"]
    print(f"\nPartie analysée : {current['match_id']}")
    print(f"Champion : {ctx.me['championName']} — Poste : {ctx.me.get('teamPosition')} — "
          f"Résultat : {'Victoire' if ctx.me['win'] else 'Défaite'}")

    rows = compare_to_average(current["flat"], averages)
    deviations = top_deviations(rows, top_n=5)
    print_top_deviations(deviations, current["match_id"], len(other_games))

    print("\n\n########## DÉTAIL COMPLET ##########")
    stats_by_category = compute_all(ctx)
    print_stats(stats_by_category)


if __name__ == "__main__":
    main()
