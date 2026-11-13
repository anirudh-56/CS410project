import json
import os
import time
import requests

INPUT_FILE = "../data/steam_apps.json"
OUTPUT_FILE = "../data/steam_games.json"
CHECKPOINT_FILE = "../data/steam_checkpoint.json"

REQUEST_DELAY = 1.5
SAVE_EVERY = 25

STEAM_DETAILS_URL = (
    "https://store.steampowered.com/api/appdetails"
)


def load_checkpoint():
    """
    Load the last processed index.

    Returns 0 if:
    - checkpoint file does not exist
    - checkpoint file is empty
    - checkpoint json is invalid
    """

    if not os.path.exists(CHECKPOINT_FILE):
        return 0

    try:
        with open(
            CHECKPOINT_FILE,
            "r",
            encoding="utf-8",
        ) as f:

            contents = f.read().strip()

            if not contents:
                return 0

            checkpoint = json.loads(contents)

        return checkpoint.get(
            "current_index",
            0,
        )

    except (
        json.JSONDecodeError,
        OSError,
    ):
        return 0


def save_checkpoint(index, app):
    """
    Save current progress.
    """

    checkpoint = {
        "current_index": index,
        "appid": app["appid"],
        "name": app.get("name", ""),
    }

    with open(
        CHECKPOINT_FILE,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            checkpoint,
            f,
            ensure_ascii=False,
            indent=2,
        )


def load_existing_games():
    """
    Load previously downloaded Steam games.

    Returns empty list if:
    - file doesn't exist
    - file is empty
    - json is corrupted
    """

    if not os.path.exists(OUTPUT_FILE):
        return []

    try:
        with open(
            OUTPUT_FILE,
            "r",
            encoding="utf-8",
        ) as f:

            contents = f.read().strip()

            if not contents:
                return []

            return json.loads(contents)

    except (
        json.JSONDecodeError,
        OSError,
    ):
        return []


def save_games(games):

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            games,
            f,
            ensure_ascii=False,
            indent=2,
        )


def get_steam_details(appid):

    response = requests.get(
        STEAM_DETAILS_URL,
        params={
            "appids": appid,
            "l": "english",
        },
        timeout=30,
    )

    if response.status_code == 429:
        raise RuntimeError("RATE_LIMIT")

    response.raise_for_status()

    payload = response.json()

    result = payload.get(str(appid))

    if not result:
        return None

    if not result.get("success"):
        return None

    return result["data"]


def main():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8",
    ) as f:

        apps = json.load(f)

    games = load_existing_games()

    existing_appids = {
        game["steam_appid"]
        for game in games
        if "steam_appid" in game
    }

    start_index = load_checkpoint()

    print(
        f"Loaded {len(games):,} existing games"
    )

    print(
        f"Loaded {len(existing_appids):,} app IDs"
    )

    print(
        f"Resuming from index "
        f"{start_index:,}"
    )

    for index in range(
        start_index,
        len(apps)
    ):

        app = apps[index]

        appid = app["appid"]

        if appid in existing_appids:
            continue

        try:

            details = get_steam_details(appid)

            if not details:
                continue

            if details.get("type") != "game":
                continue

            record = {
                "steam_appid": appid,

                "name":
                    details.get("name"),

                "short_description":
                    details.get(
                        "short_description",
                        ""
                    ),

                "detailed_description":
                    details.get(
                        "detailed_description",
                        ""
                    ),

                "genres": [
                    g["description"]
                    for g in details.get(
                        "genres",
                        []
                    )
                ],

                "categories": [
                    c["description"]
                    for c in details.get(
                        "categories",
                        []
                    )
                ],

                "developers":
                    details.get(
                        "developers",
                        []
                    ),

                "publishers":
                    details.get(
                        "publishers",
                        []
                    ),

                "release_date":
                    details.get(
                        "release_date",
                        {}
                    ).get("date"),

                "is_free":
                    details.get(
                        "is_free",
                        False
                    ),
            }

            games.append(record)
            existing_appids.add(appid)

            save_checkpoint(
                index + 1,
                app,
            )

            print(
                f"[{index:,}] "
                f"{record['name']}"
            )

            if len(games) % SAVE_EVERY == 0:

                save_games(games)

                print(
                    f"Checkpoint save: "
                    f"{len(games):,} games"
                )

            time.sleep(
                REQUEST_DELAY
            )

        except RuntimeError as exc:

            if str(exc) == "RATE_LIMIT":

                print(
                    "\n429 RATE LIMIT DETECTED"
                )

                print(
                    f"Stopping at index "
                    f"{index:,}"
                )

                print(
                    f"App ID: {appid}"
                )

                save_games(games)

                save_checkpoint(
                    index,
                    app,
                )

                return

            raise

        except Exception as exc:

            print(
                f"Error for appid "
                f"{appid}: {exc}"
            )

            continue

    save_games(games)

    print(
        "\nCompleted Steam crawl."
    )

    print(
        f"Collected "
        f"{len(games):,} games."
    )


if __name__ == "__main__":
    main()