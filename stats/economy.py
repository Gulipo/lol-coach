"""Stats économie et farm : CS/min, or/min, temps sans farm actif.

CS/min et or/min sont déjà des taux, comparables tels quels. Le temps sans
farm est ramené en % du temps de jeu (plutôt qu'en minutes brutes) car une
partie plus longue a mécaniquement plus de minutes disponibles.
"""

from stats.context import MatchContext
from stats.models import Stat

NO_FARM_NOTE = (
    "Résolution limitée à la minute (la timeline n'échantillonne le CS qu'une "
    "fois par 60s). Une minute compte comme « sans farm » si le CS (lane + "
    "jungle) n'a pas augmenté par rapport à la minute précédente. Les minutes "
    "où je suis mort sont exclues pour ne pas compter deux fois le même temps "
    "mort (déjà dans « Temps mort total »)."
)


def _inactive_farm_minutes(ctx: MatchContext) -> int:
    inactive = 0
    for minute in range(1, len(ctx.frames)):
        cs_prev = ctx.cs_at(minute - 1, ctx.participant_id)
        cs_now = ctx.cs_at(minute, ctx.participant_id)
        if cs_prev is None or cs_now is None:
            continue
        if cs_now > cs_prev:
            continue

        health_prev = ctx.health_at(minute - 1, ctx.participant_id)
        health_now = ctx.health_at(minute, ctx.participant_id)
        was_dead = (health_prev == 0) or (health_now == 0)
        if was_dead:
            continue

        inactive += 1
    return inactive


def compute(ctx: MatchContext) -> list[Stat]:
    me = ctx.me
    minutes_played = ctx.game_duration_s / 60

    total_cs = me["totalMinionsKilled"] + me["neutralMinionsKilled"]
    cs_per_min = int(total_cs / minutes_played) if minutes_played > 0 else 0
    gold_per_min = me["goldEarned"] / minutes_played if minutes_played > 0 else None

    inactive_minutes = _inactive_farm_minutes(ctx)
    total_minutes_sampled = max(1, len(ctx.frames) - 1)
    inactive_pct = inactive_minutes / total_minutes_sampled * 100

    return [
        Stat("cs_per_min", "CS par minute", cs_per_min, unit="cs/min"),
        Stat("gold_per_min", "Or par minute", gold_per_min, unit="or/min"),
        Stat(
            "no_farm_pct", "Temps sans farm actif (% du temps de jeu)",
            inactive_pct, unit="%",
            display=f"{inactive_pct:.1f}% (≈ {inactive_minutes} min)",
            approx=True,
            note=NO_FARM_NOTE,
        ),
    ]
