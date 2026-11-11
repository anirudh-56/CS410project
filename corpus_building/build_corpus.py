import json

INPUT_FILE = "../data/unified_games.json"
OUTPUT_FILE = "../data/corpus.json"


def safe_join(values):
    """
    Join a list into a single string.
    """
    if not values:
        return ""

    return " ".join(str(v) for v in values)


def build_document(game):
    """
    Build a rich text representation of a game.
    This document will be used for BOTH:
      - BM25
      - Embedding generation
    """

    sections = []

    # Title
    sections.append(f"Title: {game['title']}")

    # Description
    if game.get("description"):
        sections.append(
            f"Description: {game['description']}"
        )

    # Genres
    if game.get("genres"):
        sections.append(
            f"Genres: {safe_join(game['genres'])}"
        )

    # Themes
    if game.get("themes"):
        sections.append(
            f"Themes: {safe_join(game['themes'])}"
        )

    # Keywords
    if game.get("keywords"):
        sections.append(
            f"Keywords: {safe_join(game['keywords'])}"
        )

    # Game modes
    if game.get("game_modes"):
        sections.append(
            f"Game Modes: "
            f"{safe_join(game['game_modes'])}"
        )

    # Player perspective
    if game.get("player_perspectives"):
        sections.append(
            f"Player Perspectives: "
            f"{safe_join(game['player_perspectives'])}"
        )

    # Steam categories
    if game.get("steam_categories"):
        sections.append(
            f"Steam Categories: "
            f"{safe_join(game['steam_categories'])}"
        )

    # Platforms
    if game.get("platforms"):
        sections.append(
            f"Platforms: "
            f"{safe_join(game['platforms'])}"
        )

    # Developers
    if game.get("developers"):
        sections.append(
            f"Developers: "
            f"{safe_join(game['developers'])}"
        )

    # Publishers
    if game.get("publishers"):
        sections.append(
            f"Publishers: "
            f"{safe_join(game['publishers'])}"
        )

    return "\n".join(sections)


def main():

    with open(
        INPUT_FILE,
        encoding="utf-8"
    ) as f:

        games = json.load(f)

    corpus = []

    for doc_id, game in enumerate(games):

        corpus.append(
            {
                "doc_id": doc_id,

                "igdb_id":
                    game.get("igdb_id"),

                "steam_appid":
                    game.get("steam_appid"),

                "title":
                    game.get("title"),

                "text":
                    build_document(game),

                "metadata": {

                    "genres":
                        game.get("genres", []),

                    "themes":
                        game.get("themes", []),

                    "keywords":
                        game.get("keywords", []),

                    "game_modes":
                        game.get(
                            "game_modes",
                            []
                        ),

                    "player_perspectives":
                        game.get(
                            "player_perspectives",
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
                            "igdb_rating"
                        ),
                },
            }
        )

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


if __name__ == "__main__":
    main()