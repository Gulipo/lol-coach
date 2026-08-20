"""Client pour l'API Riot Games (Account-V1 et Match-V5)."""

import time

import requests

# Chaque plateforme (serveur) est rattachée à une région de routing
# utilisée par Account-V1 et Match-V5.
PLATFORM_TO_REGION = {
    "na1": "americas",
    "br1": "americas",
    "la1": "americas",
    "la2": "americas",
    "oc1": "americas",
    "euw1": "europe",
    "eun1": "europe",
    "tr1": "europe",
    "ru": "europe",
    "kr": "asia",
    "jp1": "asia",
}


class RiotClient:
    def __init__(self, api_key: str, platform: str):
        if platform not in PLATFORM_TO_REGION:
            raise ValueError(f"Plateforme inconnue : {platform}")
        self.api_key = api_key
        self.platform = platform
        self.region = PLATFORM_TO_REGION[platform]
        self.headers = {"X-Riot-Token": api_key}

    def _get(self, url: str, params: dict | None = None, max_retries: int = 3) -> dict:
        for attempt in range(max_retries + 1):
            response = requests.get(url, headers=self.headers, params=params)
            if response.status_code == 429 and attempt < max_retries:
                wait_s = int(response.headers.get("Retry-After", "1"))
                time.sleep(wait_s)
                continue
            response.raise_for_status()
            return response.json()
        response.raise_for_status()

    def get_puuid(self, game_name: str, tag_line: str) -> str:
        url = (
            f"https://{self.region}.api.riotgames.com/riot/account/v1/"
            f"accounts/by-riot-id/{game_name}/{tag_line}"
        )
        return self._get(url)["puuid"]

    def get_match_ids(self, puuid: str, count: int = 5) -> list[str]:
        url = (
            f"https://{self.region}.api.riotgames.com/lol/match/v5/"
            f"matches/by-puuid/{puuid}/ids"
        )
        return self._get(url, params={"count": count})

    def get_match(self, match_id: str) -> dict:
        url = f"https://{self.region}.api.riotgames.com/lol/match/v5/matches/{match_id}"
        return self._get(url)

    def get_timeline(self, match_id: str) -> dict:
        url = (
            f"https://{self.region}.api.riotgames.com/lol/match/v5/"
            f"matches/{match_id}/timeline"
        )
        return self._get(url)
