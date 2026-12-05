import json

INPUT_FILE = "../data/unified_games.json"
OUTPUT_FILE = "../data/corpus.json"


def safe_join(values):

    if not values:
        return ""

    return " ".join(
        str(v)
        for v in values
    )


def build_document(game):

    sections = []

    sections.append(
        f"Title: {game['title']}"
    )

    if game.get("description"):

        sections.append(
            f"Description: "
            f"{game['description']}"
        )

    if game.get("genres"):

        sections.append(
            f"Genres: "
            f"{safe_join(game['genres'])}"
        )

    if game.get("themes"):

        sections.append(
            f"Themes: "
            f"{safe_join(game['themes'])}"
        )

    if game.get("keywords"):

        sections.append(
            f"Keywords: "
            f"{safe_join(game['keywords'])}"
        )

    if game.get("game_modes"):

        sections.append(
            f"Game Modes: "
            f"{safe_join(game['game_modes'])}"
        )

    if game.get(
        "player_perspectives"
    ):

        sections.append(
            f"Player Perspectives: "
            f"{safe_join(game['player_perspectives'])}"
        )

    if game.get("platforms"):

        sections.append(
            f"Platforms: "
            f"{safe_join(game['platforms'])}"
        )

    if game.get(
        "steam_categories"
    ):

        sections.append(
            f"Steam Categories: "
            f"{safe_join(game['steam_categories'])}"
        )

    if game.get("developers"):

        sections.append(
            f"Developers: "
            f"{safe_join(game['developers'])}"
        )

    if game.get("publishers"):

        sections.append(
            f"Publishers: "
            f"{safe_join(game['publishers'])}"
        )

    return "\n".join(sections)


with open(
    INPUT_FILE,
    encoding="utf-8",
) as f:

    games = json.load(f)


corpus = []

for idx, game in enumerate(games):

    corpus.append({

        "doc_id": idx,

        "igdb_id": game.get("igdb_id"),

        "similar_game_ids": game.get(
            "similar_game_ids",
            [],
        ),

        "source":
            game.get(
                "source",
                "unknown"
            ),

        "title":
            game["title"],

        "text":
            build_document(
                game
            ),

        "metadata": {

            "source":
                game.get(
                    "source"
                ),

            "genres":
                game.get(
                    "genres",
                    []
                ),

            "themes":
                game.get(
                    "themes",
                    []
                ),

            "keywords":
                game.get(
                    "keywords",
                    []
                ),

            "game_modes":
                game.get(
                    "game_modes",
                    []
                ),

            "platforms":
                game.get(
                    "platforms",
                    []
                ),

            "developers":
                game.get(
                    "developers",
                    []
                ),

            "publishers":
                game.get(
                    "publishers",
                    []
                ),

            "rating":
                game.get(
                    "rating"
                ),
        },
    })


with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8",
) as f:

    json.dump(
        corpus,
        f,
        ensure_ascii=False,
        indent=2,
    )

print(
    f"Built corpus with "
    f"{len(corpus):,} documents"
)
