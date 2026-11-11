import json
import re
from rapidfuzz import fuzz


IGDB_FILE = "../data/igdb_games.json"
STEAM_FILE = "../data/steam_games.json"
OUTPUT_FILE = "../data/unified_games.json"

FUZZY_MATCH_THRESHOLD = 95


def normalize_title(title: str) -> str:
    """
    Normalize a title for matching.
    """

    title = title.lower()

    title = re.sub(
        r"[^a-z0-9 ]",
        "",
        title,
    )

    return " ".join(title.split())


def build_steam_lookup(steam_games):
    """
    Exact lookup by normalized title.
    """

    lookup = {}

    for game in steam_games:

        title = game.get("name")

        if not title:
            continue

        lookup[normalize_title(title)] = game

    return lookup


def find_steam_match(igdb_title, steam_lookup):

    normalized = normalize_title(igdb_title)

    # Exact match first
    if normalized in steam_lookup:
        return steam_lookup[normalized]

    # Fuzzy fallback
    best_match = None
    best_score = 0

    for steam_title, steam_game in steam_lookup.items():

        score = fuzz.token_sort_ratio(
            normalized,
            steam_title,
        )

        if score > best_score:
            best_score = score
            best_match = steam_game

    if best_score >= FUZZY_MATCH_THRESHOLD:
        return best_match

    return None


def extract_names(items):
    """
    Converts:

    [
      {"id":1, "name":"RPG"},
      {"id":2, "name":"Action"}
    ]

    to

    ["RPG", "Action"]
    """

    if not items:
        return []

    return [
        item["name"]
        for item in items
        if "name" in item
    ]


with open(IGDB_FILE, encoding="utf-8") as f:
    igdb_games = json.load(f)

with open(STEAM_FILE, encoding="utf-8") as f:
    steam_games = json.load(f)


steam_lookup = build_steam_lookup(steam_games)

merged_games = []

matched = 0

for igdb in igdb_games:

    title = igdb.get("name")

    if not title:
        continue

    steam = find_steam_match(
        title,
        steam_lookup,
    )

    if steam:
        matched += 1

    # Prefer Steam description
    description = ""

    if steam:

        description = (
            steam.get("detailed_description")
            or steam.get("short_description", "")
        )

    if not description:
        description = igdb.get("summary", "")

    merged_games.append(
        {
            "igdb_id": igdb.get("id"),

            "steam_appid":
                steam.get("steam_appid")
                if steam
                else None,

            "title": title,

            "description": description,

            "genres":
                extract_names(
                    igdb.get("genres", [])
                ),

            "themes":
                extract_names(
                    igdb.get("themes", [])
                ),

            "keywords":
                extract_names(
                    igdb.get("keywords", [])
                ),

            "game_modes":
                extract_names(
                    igdb.get("game_modes", [])
                ),

            "player_perspectives":
                extract_names(
                    igdb.get(
                        "player_perspectives",
                        []
                    )
                ),

            "platforms":
                extract_names(
                    igdb.get("platforms", [])
                ),

            "steam_categories":
                steam.get("categories", [])
                if steam
                else [],

            "developers":
                steam.get("developers", [])
                if steam
                else [],

            "publishers":
                steam.get("publishers", [])
                if steam
                else [],

            "release_date":
                steam.get("release_date")
                if steam
                else None,

            "igdb_rating":
                igdb.get(
                    "aggregated_rating"
                ),
        }
    )

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8",
) as f:

    json.dump(
        merged_games,
        f,
        ensure_ascii=False,
        indent=2,
    )

print(
    f"Merged {len(merged_games):,} games"
)

print(
    f"Steam matches: {matched:,}"
)

print(
    f"Match rate: "
    f"{matched/len(merged_games):.1%}"
)