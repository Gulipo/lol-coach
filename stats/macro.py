"""Stats macro : temps en jungle adverse, écart kills/morts par phase.

Le temps en jungle adverse est ramené en % du temps de jeu (les minutes
brutes s'accumulent avec la durée de la partie). Les écarts kills/morts par
phase sont ramenés à un taux "par 10 min" : les phases early (0-15) et mid
(15-25) ont une durée fixe donc c'est surtout cosmétique, mais la phase late
(25 min+) a une durée très variable d'une partie à l'autre (5 min sur une
partie qui finit à 30 min, 30 min sur une partie qui finit à 55 min) —
sans cette normalisation, comparer le brut n'aurait aucun sens.
"""

from stats.context import MatchContext
from stats.models import Stat

# Dimensions approximatives de la carte (Summoner's Rift, unités de jeu).
MAP_SIZE = 14820
RIVER_HALF_WIDTH = 1500
EDGE_LANE_MARGIN = 1000

JUNGLE_ZONE_NOTE = (
    "Zones approximatives : je n'ai pas les polygones officiels des zones de "
    "jungle. Heuristique : un point est « côté adverse » s'il est nettement "
    "au-delà de la diagonale centrale de la carte (marge = rivière) côté "
    "adverse, et pas trop proche des bords (marge = corridors de lane). "
    "Résolution limitée à la minute (une frame par 60s)."
)

# (clé, libellé, début ms, fin ms ou None)
PHASES = [
    ("early_gap_per10min", "Écart kills/morts / 10 min — Early (0-15 min)", 0, 15 * 60_000),
    ("mid_gap_per10min", "Écart kills/morts / 10 min — Mid (15-25 min)", 15 * 60_000, 25 * 60_000),
    ("late_gap_per10min", "Écart kills/morts / 10 min — Late (25 min+)", 25 * 60_000, None),
]


def _is_in_enemy_jungle(x: float, y: float, my_team_id: int) -> bool:
    diag = x + y
    if my_team_id == 100:
        past_river = diag > MAP_SIZE + RIVER_HALF_WIDTH
    else:
        past_river = diag < MAP_SIZE - RIVER_HALF_WIDTH

    near_edge = (
        x < EDGE_LANE_MARGIN or y < EDGE_LANE_MARGIN
        or x > MAP_SIZE - EDGE_LANE_MARGIN or y > MAP_SIZE - EDGE_LANE_MARGIN
    )
    return past_river and not near_edge


def _enemy_jungle_pct(ctx: MatchContext) -> float | None:
    total_frames = len(ctx.frames)
    if total_frames == 0:
        return None
    count = 0
    for minute in range(total_frames):
        pos = ctx.position_at(minute, ctx.participant_id)
        if pos is not None and _is_in_enemy_jungle(pos[0], pos[1], ctx.team_id):
            count += 1
    return count / total_frames * 100


def _kill_death_gap_by_phase(ctx: MatchContext) -> list[Stat]:
    kills = ctx.events_of_type("CHAMPION_KILL")
    game_duration_ms = ctx.game_duration_s * 1000
    stats = []

    for key, label, start_ms, end_ms in PHASES:
        phase_end_ms = end_ms if end_ms is not None else game_duration_ms
        window_ms = max(0, min(phase_end_ms, game_duration_ms) - start_ms)

        if window_ms <= 0:
            stats.append(Stat(key, label, None, unit="gap/10min",
                               note="Partie trop courte pour atteindre cette phase"))
            continue

        def in_phase(ts):
            return start_ms <= ts < start_ms + window_ms

        my_kills = sum(1 for e in kills if in_phase(e["timestamp"]) and e["killerId"] == ctx.participant_id)
        my_assists = sum(
            1 for e in kills
            if in_phase(e["timestamp"]) and ctx.participant_id in e.get("assistingParticipantIds", [])
        )
        my_deaths = sum(1 for e in kills if in_phase(e["timestamp"]) and e["victimId"] == ctx.participant_id)
        gap = (my_kills + my_assists) - my_deaths
        gap_per_10min = gap / window_ms * 10 * 60_000

        stats.append(Stat(
            key, label, gap_per_10min, unit="gap/10min",
            display=f"{gap_per_10min:+.1f} (brut sur la phase : K{my_kills} A{my_assists} D{my_deaths})",
        ))
    return stats


def compute(ctx: MatchContext) -> list[Stat]:
    jungle_pct = _enemy_jungle_pct(ctx)

    stats = [
        Stat(
            "enemy_jungle_pct", "Temps en jungle adverse (% du temps de jeu)",
            jungle_pct, unit="%", approx=True, note=JUNGLE_ZONE_NOTE,
        ),
    ]
    stats.extend(_kill_death_gap_by_phase(ctx))
    return stats
