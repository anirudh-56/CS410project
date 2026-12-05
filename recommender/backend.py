"""
backend for the game recommender.
"""

import re

from recommender.hybrid_search import (
    BM25Index,
    hybrid_search,
    load_corpus,
)

_games = None
_bm25 = None

def load_recommender():
    """Load the corpus and build BM25 once per server process."""
    global _games, _bm25

    if _games is None:
        _games = load_corpus()
        _bm25 = BM25Index(
            [game["text"] for game in _games]
        )

    return _games, _bm25

def extract_description(game):
    """Pull the description section from the searchable corpus text."""
    match = re.search(
        r"Description:\s*(.*?)(?=\n(?:Genres|Themes|Keywords|"
        r"Game Modes|Player Perspectives|Platforms|Steam Categories|"
        r"Developers|Publishers):|$)",
        game.get("text", ""),
        flags=re.DOTALL,
    )

    if not match:
        return ""

    return " ".join(match.group(1).split())

def build_explanation(game):
    """Create a short explanation suitable for the frontend."""
    """Create a short explanation suitable for the frontend."""
    matched_metadata = game.get("matched_metadata", [])

    if matched_metadata:
        return "Matched: " + ", ".join(matched_metadata)

    return (
        "Matched through title, description, "
        "and semantic similarity."
    )

def format_result(game):
    """Convert an internal search result into a frontend-ready object."""
    metadata = game.get("metadata", {})

    return {
        "title": game["title"],
        "score": game["hybrid_score"],
        "description": extract_description(game),
        "genres": metadata.get("genres", []),
        "platforms": metadata.get("platforms", []),
        "id": game.get("igdb_id") or game["doc_id"],
        "cover_url": None,
        
        "image_url": None,

        "explanation": build_explanation(game),

        # Optional fields (mostly for debugging, could be useful)
        "source": game.get("source"),
        "igdb_id": game.get("igdb_id"),
        "metadata_matches": game.get("matched_metadata", []),
        "score_breakdown": {
            "bm25": game.get("bm25_normalized"),
            "semantic": game.get("semantic_normalized"),
            "metadata": game.get("metadata_score"),
        },
    }

def recommend(query, top_k=10):
    """
    Return ranked game recommendations for a natural-language query.

    Example:
        results = recommend(
            "co-op fantasy RPG with crafting",
            top_k=10,
        )
    """
    if not isinstance(query, str) or not query.strip():
        return []

    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    games, bm25 = load_recommender()

    results, _, _ = hybrid_search(
        query=query.strip(),
        games=games,
        bm25=bm25,
        top_k=top_k,
    )

    return [
        format_result(game)
        for game in results
    ]

if __name__ == "__main__":
    test_query = "single-player fantasy RPG on PC"

    for result in recommend(test_query, top_k=3):
        print(result)