"""Stats survie : temps mort total, morts évitables.

Temps mort ramené en % de la durée de partie (plutôt qu'en minutes brutes)
car une partie plus longue accumule mécaniquement plus de temps mort même à
fréquence de mort égale. Le ratio de morts évitables est déjà normalisé par
le nombre total de morts de cette partie.
"""

from stats.context import MatchContext, distance
from stats.models import Stat

ISOLATION_THRESHOLD = 4000  # unités de map, distance approx. d'une lane et demie
LANE_PHASE_END_MS = 15 * 60_000

AVOIDABLE_NOTE = (
    "Proxy = mort solitaire, loin de toute aide. Avant 15 min (phase de lane), "
    "je compare uniquement à mon jungler et/ou mon support (les seuls dont le "
    "déplacement vers ma lane serait normal) plutôt qu'aux 4 coéquipiers, sinon "
    "presque toute mort en lane solo (mid/top) serait comptée à tort comme "
    "évitable. Après 15 min, je compare aux 4 coéquipiers. Position prise à la "
    "frame la plus proche (résolution ≤59s), seuil d'isolement = "
    f"{ISOLATION_THRESHOLD} unités. Ce n'est pas une évaluation réelle "
    "d'évitabilité (positionnement, sorts disponibles, etc.), juste une "
    "approximation par isolement géographique."
)


def _nearest_ally_distance(ctx: MatchContext, death_pos: tuple, minute: int, candidates: list) -> float | None:
    distances = []
    for teammate in candidates:
        ally_pos = ctx.position_at(minute, teammate["participantId"])
        if ally_pos is not None:
            distances.append(distance(death_pos, ally_pos))
    return min(distances) if distances else None


def _is_isolated_death(ctx: MatchContext, death_event: dict) -> bool | None:
    timestamp = death_event["timestamp"]
    minute = ctx.minute_of(timestamp)
    death_pos = (death_event["position"]["x"], death_event["position"]["y"])

    if timestamp < LANE_PHASE_END_MS:
        candidates = [
            p for p in (
                ctx.teammate_with_position("JUNGLE"),
                ctx.teammate_with_position("UTILITY"),
            )
            if p is not None
        ]
        if not candidates:
            candidates = ctx.teammates
    else:
        candidates = ctx.teammates

    nearest = _nearest_ally_distance(ctx, death_pos, minute, candidates)
    if nearest is None:
        return None
    return nearest > ISOLATION_THRESHOLD


def compute(ctx: MatchContext) -> list[Stat]:
    total_dead_s = ctx.me["totalTimeSpentDead"]
    dead_pct = total_dead_s / ctx.game_duration_s * 100 if ctx.game_duration_s > 0 else None
    dead_minutes, dead_seconds = divmod(total_dead_s, 60)

    deaths = ctx.my_death_events()
    isolation_results = [_is_isolated_death(ctx, e) for e in deaths]
    avoidable_count = sum(1 for r in isolation_results if r is True)
    unknown_count = sum(1 for r in isolation_results if r is None)
    avoidable_pct = avoidable_count / len(deaths) * 100 if deaths else None

    detail_note = AVOIDABLE_NOTE
    if unknown_count:
        detail_note += f" ({unknown_count} mort(s) non classable(s) faute de données de position.)"

    return [
        Stat(
            "death_time_pct", "Temps mort (% de la durée de partie)", dead_pct, unit="%",
            display=f"{dead_pct:.1f}% (≈ {dead_minutes} min {dead_seconds}s)" if dead_pct is not None else None,
        ),
        Stat(
            "avoidable_death_pct", "Morts évitables / isolées (% de mes morts)",
            avoidable_pct, unit="%",
            display=f"{avoidable_pct:.0f}% ({avoidable_count}/{len(deaths)})" if avoidable_pct is not None else "0/0",
            approx=True,
            note=detail_note,
        ),
    ]
