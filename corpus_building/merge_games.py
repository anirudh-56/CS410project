import json
import re
from rapidfuzz import fuzz, process

IGDB_FILE = "../data/igdb_games.json"
STEAM_FILE = "../data/steam_games.json"
OUTPUT_FILE = "../data/unified_games.json"

HIGH_CONFIDENCE_THRESHOLD = 97


def normalize_title(title: str) -> str:
    title = title.lower()

    title = re.sub(
        r"[^a-z0-9 ]",
        "",
        title,
    )

    return " ".join(title.split())


def extract_names(items):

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


steam_lookup = {}
steam_titles = []
steam_by_normalized_title = {}

for steam in steam_games:

    title = steam.get("name")

    if not title:
        continue

    normalized_steam_title = normalize_title(title)

    steam_lookup[normalized_steam_title] = steam
    steam_titles.append(normalized_steam_title)
    steam_by_normalized_title[normalized_steam_title] = steam


matched_steam_ids = set()
unified_games = []

# ----------------------------------
# First pass: IGDB → Steam matching
# ----------------------------------

for igdb in igdb_games:

    title = igdb["name"]

    normalized_title = normalize_title(title)

    best_match = steam_lookup.get(normalized_title)
    best_score = 100 if best_match else 0

    if best_match is None:

        match = process.extractOne(
            normalized_title,
            steam_titles,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=HIGH_CONFIDENCE_THRESHOLD,
        )

        if match:
            matched_title, best_score, _ = match
            best_match = steam_by_normalized_title[matched_title]

    if (
        best_match
        and best_score >= HIGH_CONFIDENCE_THRESHOLD
    ):

        matched_steam_ids.add(
            best_match["steam_appid"]
        )

        description = (
            best_match.get(
                "detailed_description"
            )
            or best_match.get(
                "short_description"
            )
            or igdb.get("summary", "")
        )

        unified_games.append({

            "source": "merged",

            "igdb_id": igdb.get("id"),

            "similar_game_ids": igdb.get(
                "similar_games",
                [],
            ),

            "title": title,

            "description": description,

            "genres":
                extract_names(
                    igdb.get(
                        "genres",
                        []
                    )
                ),

            "themes":
                extract_names(
                    igdb.get(
                        "themes",
                        []
                    )
                ),

            "keywords":
                extract_names(
                    igdb.get(
                        "keywords",
                        []
                    )
                ),

            "game_modes":
                extract_names(
                    igdb.get(
                        "game_modes",
                        []
                    )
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
                    igdb.get(
                        "platforms",
                        []
                    )
                ),

            "steam_categories":
                best_match.get(
                    "categories",
                    []
                ),

            "developers":
                best_match.get(
                    "developers",
                    []
                ),

            "publishers":
                best_match.get(
                    "publishers",
                    []
                ),

            "rating":
                igdb.get(
                    "aggregated_rating"
                ),
        })

    else:

        unified_games.append({

            "source": "igdb",

            "igdb_id": igdb.get("id"),

            "similar_game_ids": igdb.get(
                "similar_games",
                [],
            ),

            "title": title,

            "description":
                igdb.get(
                    "summary",
                    ""
                ),

            "genres":
                extract_names(
                    igdb.get(
                        "genres",
                        []
                    )
                ),

            "themes":
                extract_names(
                    igdb.get(
                        "themes",
                        []
                    )
                ),

            "keywords":
                extract_names(
                    igdb.get(
                        "keywords",
                        []
                    )
                ),

            "game_modes":
                extract_names(
                    igdb.get(
                        "game_modes",
                        []
                    )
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
                    igdb.get(
                        "platforms",
                        []
                    )
                ),

            "rating":
                igdb.get(
                    "aggregated_rating"
                ),
        })


# ----------------------------------
# Add Steam-only titles
# ----------------------------------

for steam in steam_games:

    if (
        steam["steam_appid"]
        in matched_steam_ids
    ):
        continue

    description = (
        steam.get(
            "detailed_description"
        )
        or steam.get(
            "short_description"
        )
        or ""
    )

    unified_games.append({

        "source": "steam",

        "igdb_id": None,

        "similar_game_ids": [],

        "title": steam["name"],

        "description": description,

        "genres":
            steam.get(
                "genres",
                []
            ),

        "steam_categories":
            steam.get(
                "categories",
                []
            ),

        "developers":
            steam.get(
                "developers",
                []
            ),

        "publishers":
            steam.get(
                "publishers",
                []
            ),
    })


with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8",
) as f:

    json.dump(
        unified_games,
        f,
        ensure_ascii=False,
        indent=2,
    )

print(
    f"Created {len(unified_games):,} records"
)
