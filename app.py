"""Interface web (Flask) : liste des parties + détail par partie avec onglets."""

import os

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, url_for

from api.riot_client import RiotClient
from stats.history import fetch_history
from web.presentation import build_match_detail, match_summary

load_dotenv()

HISTORY_SIZE = 20

app = Flask(__name__)

_cache: dict = {"history": None}


def _get_client() -> RiotClient:
    return RiotClient(os.environ["RIOT_API_KEY"], os.environ["RIOT_PLATFORM"])


def _load_history() -> list[dict]:
    client = _get_client()
    puuid = client.get_puuid(os.environ["RIOT_GAME_NAME"], os.environ["RIOT_TAG_LINE"])

    def on_progress(i, total, match_id):
        print(f"  [{i}/{total}] {match_id}")

    print(f"Récupération et calcul des stats sur les {HISTORY_SIZE} dernières parties...")
    history = fetch_history(client, puuid, count=HISTORY_SIZE, on_progress=on_progress)
    print("Terminé.")
    return history


def _get_history() -> list[dict]:
    if _cache["history"] is None:
        _cache["history"] = _load_history()
    return _cache["history"]


@app.route("/")
def index():
    history = _get_history()
    matches = [match_summary(entry) for entry in history]
    return render_template("index.html", matches=matches)


@app.route("/refresh", methods=["POST"])
def refresh():
    _cache["history"] = _load_history()
    return redirect(url_for("index"))


@app.route("/match/<match_id>")
def match_detail(match_id):
    history = _get_history()
    entry = next((e for e in history if e["match_id"] == match_id), None)
    if entry is None:
        abort(404)
    detail = build_match_detail(entry, history)
    return render_template("match.html", match=detail)


if __name__ == "__main__":
    app.run(debug=True)
