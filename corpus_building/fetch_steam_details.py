import json
import time
import requests

INPUT_FILE = "../data/steam_apps.json"
OUTPUT_FILE = "../data/steam_games.json"

REQUEST_DELAY = 1
MAX_GAMES = 100


def get_details(appid):

    url = (
        "https://store.steampowered.com/"
        "api/appdetails"
    )

    response = requests.get(
        url,
        params={
            "appids": appid,
            "l": "english"
        },
        timeout=30
    )

    response.raise_for_status()

    payload = response.json()

    result = payload.get(str(appid))

    if not result:
        return None

    if not result.get("success"):
        return None

    return result["data"]


with open(INPUT_FILE, encoding="utf-8") as f:
    apps = json.load(f)

games = []

for row in apps[:MAX_GAMES]:

    appid = row["appid"]

    try:

        data = get_details(appid)

        if not data:
            continue

        if data.get("type") != "game":
            continue

        record = {
            "steam_appid": appid,
            "name": data.get("name"),
            "short_description":
                data.get("short_description", ""),
            "detailed_description":
                data.get("detailed_description", ""),
            "genres": [
                g["description"]
                for g in data.get("genres", [])
            ],
            "categories": [
                c["description"]
                for c in data.get("categories", [])
            ],
            "developers":
                data.get("developers", []),
            "publishers":
                data.get("publishers", []),
            "release_date":
                data.get("release_date", {})
                    .get("date")
        }

        games.append(record)

        print(
            f"{len(games)} "
            f"{record['name']}"
        )

        time.sleep(REQUEST_DELAY)

    except Exception as e:
        print(e)

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        games,
        f,
        ensure_ascii=False,
        indent=2
    )