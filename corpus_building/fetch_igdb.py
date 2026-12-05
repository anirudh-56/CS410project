
import json
import os
import requests
import time
from dotenv import load_dotenv

load_dotenv()

TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")

OUTPUT_FILE = "../data/igdb_games.json"

# IGDB limits
BATCH_SIZE = 500
MAX_GAMES = 10000

# 4 requests/sec = 1 request every 0.25 sec
REQUEST_DELAY = 0.25

TOKEN_URL = "https://id.twitch.tv/oauth2/token"
IGDB_URL = "https://api.igdb.com/v4/games"


def get_access_token():
    response = requests.post(
        TOKEN_URL,
        params={
            "client_id": TWITCH_CLIENT_ID,
            "client_secret": TWITCH_CLIENT_SECRET,
            "grant_type": "client_credentials",
        },
        timeout=30,
    )

    response.raise_for_status()

    return response.json()["access_token"]


def execute_query(headers, query, retries=3):
    """
    Execute a single IGDB query with retry logic.
    """

    for attempt in range(retries):

        try:
            response = requests.post(
                IGDB_URL,
                headers=headers,
                data=query,
                timeout=60,
            )

            response.raise_for_status()

            # Rate limit protection
            time.sleep(REQUEST_DELAY)

            return response.json()

        except requests.exceptions.RequestException as e:

            print(
                f"Attempt {attempt + 1}/{retries} failed: {e}"
            )

            if attempt < retries - 1:
                time.sleep(2)

    return []


def build_query(limit, offset):
    return f"""
    fields
        id,
        name,
        summary,
        genres.name,
        themes.name,
        keywords.name,
        game_modes.name,
        player_perspectives.name,
        platforms.name,
        first_release_date,
        aggregated_rating,
        external_games.category,
        external_games.uid,
        similar_games;

    where summary != null;

    sort aggregated_rating desc;

    limit {limit};
    offset {offset};
    """


def main():

    token = get_access_token()

    headers = {
        "Client-ID": TWITCH_CLIENT_ID,
        "Authorization": f"Bearer {token}",
    }

    all_games = []
    offset = 0

    while len(all_games) < MAX_GAMES:

        query = build_query(
            limit=BATCH_SIZE,
            offset=offset,
        )

        print(
            f"Fetching offset={offset} "
            f"(current total={len(all_games)})"
        )

        batch = execute_query(
            headers=headers,
            query=query,
        )

        if not batch:
            print("No more games returned.")
            break

        all_games.extend(batch)

        print(
            f"Retrieved {len(batch)} games "
            f"(total={len(all_games)})"
        )

        offset += BATCH_SIZE

    # Trim excess if needed
    all_games = all_games[:MAX_GAMES]

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            all_games,
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(
        f"\nSaved {len(all_games):,} games "
        f"to {OUTPUT_FILE}"
    )

    games_with_similar_titles = sum(
        1
        for game in all_games
        if game.get("similar_games")
    )

    similar_game_links = sum(
        len(game.get("similar_games", []))
        for game in all_games
    )

    print(
        f"Preserved {similar_game_links:,} similar-game links "
        f"across {games_with_similar_titles:,} games"
    )


if __name__ == "__main__":
    main()
