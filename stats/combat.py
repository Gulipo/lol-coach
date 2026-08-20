"""Stats combats et impact : KDA, dégâts, participation aux kills.

Les dégâts bruts (infligés/reçus) sont ramenés "par minute" : une partie de
45 min accumule mécaniquement plus de dégâts totaux qu'une partie de 20 min,
donc le total brut n'est pas comparable d'une partie à l'autre.
"""

from stats.context import MatchContext
from stats.models import Stat


def compute(ctx: MatchContext) -> list[Stat]:
    me = ctx.me
    challenges = me.get("challenges", {})
    minutes = ctx.game_duration_s / 60

    kills, deaths, assists = me["kills"], me["deaths"], me["assists"]
    kda_ratio = (kills + assists) / deaths if deaths > 0 else float(kills + assists)

    dmg_to_champions_per_min = me["totalDamageDealtToChampions"] / minutes if minutes > 0 else None
    dmg_taken_per_min = me["totalDamageTaken"] / minutes if minutes > 0 else None

    team_dmg_pct = challenges.get("teamDamagePercentage")
    kill_participation = challenges.get("killParticipation")

    return [
        Stat("kda_ratio", "KDA", kda_ratio, unit="ratio",
             display=f"{kills}/{deaths}/{assists} ({kda_ratio:.2f})"),
        Stat("dmg_to_champions_per_min", "Dégâts aux champions / min",
             dmg_to_champions_per_min, unit="dmg/min"),
        Stat("dmg_taken_per_min", "Dégâts reçus / min", dmg_taken_per_min, unit="dmg/min"),
        Stat("team_damage_pct", "% des dégâts d'équipe",
             team_dmg_pct * 100 if team_dmg_pct is not None else None, unit="%",
             note=None if team_dmg_pct is not None else "Non fourni par Riot pour cette partie"),
        Stat("kill_participation_pct", "Kill participation",
             kill_participation * 100 if kill_participation is not None else None, unit="%",
             note=None if kill_participation is not None else "Non fourni par Riot pour cette partie"),
    ]
