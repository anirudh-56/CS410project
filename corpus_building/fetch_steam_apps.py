import os
import requests
import json
import time
from dotenv import load_dotenv


load_dotenv()
STEAM_API_KEY = os.getenv("STEAM_API_KEY")
print(STEAM_API_KEY)

OUTPUT_FILE = "../data/steam_apps.json"

MAX_RESULTS = 50000
REQUEST_DELAY = 0.25

URL = (
    "https://api.steampowered.com/"
    "IStoreService/GetAppList/v1/"
)


def fetch_page(last_appid=0):
    """
    Fetch a single page of Steam app metadata.
    """

    input_json = {
        "include_games": True,
        "include_dlc": False,
        "include_software": False,
        "include_videos": False,
        "include_hardware": False,
        "have_description_language": "english",
        "max_results": MAX_RESULTS,
        "last_appid": last_appid,
    }

    response = requests.get(
        URL,
        params={
            "key": STEAM_API_KEY,
            "input_json": json.dumps(input_json)
        },
        timeout=60,
    )

    response.raise_for_status()

    return response.json()["response"]


def fetch_all_apps():

    all_apps = []
    last_appid = 0

    while True:

        data = fetch_page(last_appid)

        batch = data.get("apps", [])

        if not batch:
            break

        all_apps.extend(batch)

        print(
            f"Retrieved {len(batch):,} apps "
            f"(total={len(all_apps):,})"
        )

        if not data.get("have_more_results", False):
            break

        last_appid = batch[-1]["appid"]

        time.sleep(REQUEST_DELAY)

    return all_apps


def main():

    apps = fetch_all_apps()

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            apps,
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(
        f"Saved {len(apps):,} Steam apps "
        f"to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()