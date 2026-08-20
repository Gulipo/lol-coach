"""Stats early game (0-15 min) : or, CS, morts, écart avec l'adversaire direct, premier sang.

Toutes ces stats sont déjà évaluées à un instant fixe (10 ou 15 min) : pas besoin
de les ramener "par minute", elles sont comparables telles quelles entre parties
(à condition que la partie ait duré assez longtemps pour atteindre cet instant).
"""

from stats.context import MatchContext
from stats.models import Stat


def compute(ctx: MatchContext) -> list[Stat]:
    stats = []

    gold_10 = ctx.gold_at(10, ctx.participant_id)
    gold_15 = ctx.gold_at(15, ctx.participant_id)
    stats.append(Stat("gold_10", "Or à 10 min", gold_10, unit="or"))
    stats.append(Stat("gold_15", "Or à 15 min", gold_15, unit="or"))

    cs_10 = ctx.cs_at(10, ctx.participant_id)
    stats.append(Stat("cs_10", "CS à 10 min", cs_10, unit="cs"))

    deaths_before_10 = sum(
        1 for e in ctx.my_death_events() if e["timestamp"] < 10 * 60_000
    )
    stats.append(Stat("deaths_before_10", "Morts avant 10 min", deaths_before_10, unit="morts"))

    opponent = ctx.direct_opponent()
    cs_gap_note = None
    cs_gap_value = None
    if opponent is not None:
        opp_cs_10 = ctx.cs_at(10, opponent["participantId"])
        if cs_10 is not None and opp_cs_10 is not None:
            cs_gap_value = cs_10 - opp_cs_10
            cs_gap_note = f"Cette partie : vs {opponent['championName']} ({opponent.get('teamPosition')})"
        else:
            cs_gap_note = "Partie trop courte pour avoir une frame à 10 min"
    else:
        cs_gap_note = "Aucun adversaire avec le même poste identifié"
    stats.append(Stat(
        "cs_gap_10", "Écart de CS à 10 min vs adversaire direct", cs_gap_value,
        unit="cs", note=cs_gap_note,
    ))

    first_blood = ctx.me.get("firstBloodKill") or ctx.me.get("firstBloodAssist")
    stats.append(Stat(
        "first_blood", "Premier sang (kill ou assist)", 1.0 if first_blood else 0.0,
        unit="bool", display="Oui" if first_blood else "Non",
    ))

    return stats
