"""Stats vision : score, wards posées/détruites, temps de control ward actif.

Score de vision et nombre de wards s'accumulent avec la durée de la partie :
ramenés "par minute". Le temps de control ward actif est ramené en % de la
durée de la partie plutôt qu'en minutes brutes, pour la même raison.
"""

from stats.context import MatchContext
from stats.models import Stat

CONTROL_WARD_NOTE = (
    "Approximation haute : l'API ne relie pas un WARD_KILL à la ward précise "
    "posée (pas d'identifiant partagé, et WARD_KILL n'a pas de position). "
    "Pour chaque control ward que j'ai posée, je prends le prochain WARD_KILL "
    "de type CONTROL_WARD survenu après, sans garantie que ce soit la même ward "
    "(peut appartenir à un coéquipier). À défaut de kill trouvé, je compte jusqu'à "
    "la fin de partie. À prendre comme un majorant, pas une mesure exacte."
)


def _control_ward_active_seconds(ctx: MatchContext) -> int:
    my_placements = sorted(
        e["timestamp"]
        for e in ctx.events_of_type("WARD_PLACED")
        if e.get("creatorId") == ctx.participant_id and e.get("wardType") == "CONTROL_WARD"
    )
    kill_timestamps = sorted(
        e["timestamp"]
        for e in ctx.events_of_type("WARD_KILL")
        if e.get("wardType") == "CONTROL_WARD"
    )
    game_end_ms = ctx.game_duration_s * 1000

    total_ms = 0
    kill_idx = 0
    for placed_ts in my_placements:
        while kill_idx < len(kill_timestamps) and kill_timestamps[kill_idx] < placed_ts:
            kill_idx += 1
        end_ts = kill_timestamps[kill_idx] if kill_idx < len(kill_timestamps) else game_end_ms
        total_ms += max(0, end_ts - placed_ts)
        kill_idx += 1

    return total_ms // 1000


def compute(ctx: MatchContext) -> list[Stat]:
    me = ctx.me
    minutes = ctx.game_duration_s / 60

    active_s = _control_ward_active_seconds(ctx)
    uptime_pct = active_s / ctx.game_duration_s * 100 if ctx.game_duration_s > 0 else None
    active_minutes, active_seconds = divmod(active_s, 60)

    return [
        Stat("vision_score_per_min", "Vision score / min",
             me["visionScore"] / minutes if minutes > 0 else None, unit="score/min"),
        Stat("wards_placed_per_min", "Wards posées / min",
             me["wardsPlaced"] / minutes if minutes > 0 else None, unit="wards/min"),
        Stat("wards_killed_per_min", "Wards détruites / min",
             me["wardsKilled"] / minutes if minutes > 0 else None, unit="wards/min"),
        Stat(
            "control_ward_uptime_pct", "Vision de control ward active (% du temps de jeu)",
            uptime_pct, unit="%",
            display=f"{uptime_pct:.1f}% (≈ {active_minutes} min {active_seconds}s)" if uptime_pct is not None else None,
            approx=True,
            note=CONTROL_WARD_NOTE,
        ),
    ]
