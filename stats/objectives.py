"""Stats objectifs : tourelles, dragons/barons, dégâts structures.

Ramenés à une base commune (par 30 min pour les compteurs d'objectifs, par
minute pour les dégâts) car une partie plus longue offre mécaniquement plus
d'occasions de prendre des tourelles/dragons/barons.
"""

from stats.context import MatchContext
from stats.models import Stat


def compute(ctx: MatchContext) -> list[Stat]:
    me = ctx.me
    challenges = me.get("challenges", {})
    minutes = ctx.game_duration_s / 60

    def per_30(total):
        if total is None or minutes <= 0:
            return None
        return total / minutes * 30

    dragon_takedowns = challenges.get("dragonTakedowns")
    baron_takedowns = challenges.get("baronTakedowns")

    return [
        Stat("turrets_per_30min", "Tourelles détruites / 30 min",
             per_30(me["turretKills"]), unit="tourelles/30min"),
        Stat("dragon_participation_per_30min", "Participation dragons / 30 min",
             per_30(dragon_takedowns), unit="dragons/30min",
             note=None if dragon_takedowns is not None else "Non fourni par Riot pour cette partie"),
        Stat("baron_participation_per_30min", "Participation barons / 30 min",
             per_30(baron_takedowns), unit="barons/30min",
             note=None if baron_takedowns is not None else "Non fourni par Riot pour cette partie"),
        Stat("structure_dmg_per_min", "Dégâts aux structures / min",
             me["damageDealtToBuildings"] / minutes if minutes > 0 else None, unit="dmg/min"),
    ]
