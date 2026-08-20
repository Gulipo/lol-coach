"""Rassemble les données brutes (match + timeline) et expose des accès pratiques
pour les modules de calcul de stats.
"""

import math


class MatchContext:
    def __init__(self, match: dict, timeline: dict, puuid: str):
        self.match = match
        self.timeline = timeline
        self.puuid = puuid

        self.info = match["info"]
        self.participants = self.info["participants"]
        self.me = next(p for p in self.participants if p["puuid"] == puuid)
        self.participant_id = self.me["participantId"]
        self.team_id = self.me["teamId"]

        self.teammates = [
            p for p in self.participants
            if p["teamId"] == self.team_id and p["participantId"] != self.participant_id
        ]
        self.opponents = [p for p in self.participants if p["teamId"] != self.team_id]

        self.game_duration_s = self.info["gameDuration"]

        self.frames = timeline["info"]["frames"]
        self.frame_interval_ms = timeline["info"]["frameInterval"]

        self.events = [
            event for frame in self.frames for event in frame["events"]
        ]

    # -- participants -------------------------------------------------

    def direct_opponent(self):
        """Adversaire avec le même teamPosition (ex: MIDDLE vs MIDDLE)."""
        my_position = self.me.get("teamPosition")
        if not my_position:
            return None
        return next(
            (p for p in self.opponents if p.get("teamPosition") == my_position),
            None,
        )

    def teammate_with_position(self, team_position: str):
        return next(
            (p for p in self.teammates if p.get("teamPosition") == team_position),
            None,
        )

    # -- timeline frames ------------------------------------------------

    def frame_at_minute(self, minute: int) -> dict | None:
        if minute < 0 or minute >= len(self.frames):
            return None
        return self.frames[minute]

    def participant_frame(self, minute: int, participant_id: int) -> dict | None:
        frame = self.frame_at_minute(minute)
        if frame is None:
            return None
        return frame["participantFrames"].get(str(participant_id))

    def cs_at(self, minute: int, participant_id: int) -> int | None:
        pf = self.participant_frame(minute, participant_id)
        if pf is None:
            return None
        return pf["minionsKilled"] + pf["jungleMinionsKilled"]

    def gold_at(self, minute: int, participant_id: int) -> int | None:
        pf = self.participant_frame(minute, participant_id)
        if pf is None:
            return None
        return pf["totalGold"]

    def position_at(self, minute: int, participant_id: int) -> tuple | None:
        pf = self.participant_frame(minute, participant_id)
        if pf is None:
            return None
        pos = pf["position"]
        return (pos["x"], pos["y"])

    def health_at(self, minute: int, participant_id: int) -> int | None:
        pf = self.participant_frame(minute, participant_id)
        if pf is None:
            return None
        return pf["championStats"]["health"]

    def minute_of(self, timestamp_ms: int) -> int:
        return timestamp_ms // self.frame_interval_ms

    # -- events -----------------------------------------------------

    def events_of_type(self, event_type: str) -> list:
        return [e for e in self.events if e["type"] == event_type]

    def my_death_events(self) -> list:
        return [
            e for e in self.events_of_type("CHAMPION_KILL")
            if e["victimId"] == self.participant_id
        ]


def distance(pos_a: tuple, pos_b: tuple) -> float:
    return math.dist(pos_a, pos_b)
