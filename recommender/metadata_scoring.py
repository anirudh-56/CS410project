"""
Metadata-only scoring baseline for the Video Game Recommendation System.

Run from the repository root:
    python recommender/metadata_scoring.py
"""

import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.json"

def normalize_text(text):
    """Lowercase text and replace punctuation/hyphens with spaces."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def load_corpus(corpus_path=CORPUS_PATH):
    """Load game documents and their structured metadata."""
    with open(corpus_path, "r", encoding="utf-8") as file:
        return json.load(file)

def contains_phrase(text, phrase):
    """
    Return True when a normalized metadata value contains a whole phrase.
    """
    normalized_text = normalize_text(text)
    normalized_phrase = normalize_text(phrase)

    pattern = rf"\b{re.escape(normalized_phrase)}\b"
    return bool(re.search(pattern, normalized_text))

def extract_constraints(query):
    """
    Convert recognized query terms into structured metadata constraints.

    Each constraint has:
    - label: human-readable detected term
    - field: metadata field to search
    - accepted_values: possible values that satisfy it
    """
    normalized_query = normalize_text(query)
    constraints = []

    supported_constraints = [
        {
            "label": "single player",
            "field": "game_modes",
            "query_terms": ["single player", "singleplayer", "solo"],
            "accepted_values": ["single player"],
        },
        {
            "label": "multiplayer",
            "field": "game_modes",
            "query_terms": ["multiplayer", "multi player"],
            "accepted_values": ["multiplayer"],
        },
        {
            "label": "co-op",
            "field": "game_modes",
            "query_terms": ["co op", "cooperative", "co operative"],
            "accepted_values": ["co operative", "multiplayer"],
        },
        {
            "label": "fantasy",
            "field": "themes",
            "query_terms": ["fantasy"],
            "accepted_values": ["fantasy"],
        },
        {
            "label": "science fiction",
            "field": "themes",
            "query_terms": ["science fiction", "sci fi"],
            "accepted_values": ["science fiction"],
        },
        {
            "label": "open world",
            "field": "themes",
            "query_terms": ["open world"],
            "accepted_values": ["open world"],
        },
        {
            "label": "RPG",
            "field": "genres",
            "query_terms": ["rpg", "role playing", "roleplaying"],
            "accepted_values": ["rpg", "role playing"],
        },
        {
            "label": "fighting",
            "field": "genres",
            "query_terms": ["fighting", "fighter"],
            "accepted_values": ["fighting"],
        },
        {
            "label": "shooter",
            "field": "genres",
            "query_terms": ["shooter"],
            "accepted_values": ["shooter"],
        },
        {
            "label": "puzzle",
            "field": "genres",
            "query_terms": ["puzzle"],
            "accepted_values": ["puzzle"],
        },
        {
            "label": "PC",
            "field": "platforms",
            "query_terms": ["pc", "windows", "computer"],
            "accepted_values": ["pc", "microsoft windows"],
        },
        {
            "label": "PlayStation",
            "field": "platforms",
            "query_terms": ["playstation", "ps4", "ps5"],
            "accepted_values": ["playstation"],
        },
        {
            "label": "Xbox",
            "field": "platforms",
            "query_terms": ["xbox"],
            "accepted_values": ["xbox"],
        },
        {
            "label": "Nintendo Switch",
            "field": "platforms",
            "query_terms": ["switch", "nintendo switch"],
            "accepted_values": ["nintendo switch"],
        },
        {
            "label": "crafting",
            "field": "keywords",
            "query_terms": ["crafting", "craft"],
            "accepted_values": ["crafting"],
        },
    ]

    for constraint in supported_constraints:
        query_contains_term = any(
            contains_phrase(normalized_query, term)
            for term in constraint["query_terms"]
        )

        if query_contains_term:
            constraints.append(constraint)

    return constraints

def game_matches_constraint(game, constraint):
    """Check whether a game's metadata satisfies one query constraint."""
    metadata = game.get("metadata", {})
    values = metadata.get(constraint["field"], [])

    for value in values:
        for accepted_value in constraint["accepted_values"]:
            if contains_phrase(value, accepted_value):
                return True

    return False

def score_game_metadata(game, constraints):
    """
    Calculate a score from 0.0 to 1.0.

    A game earns one point for every recognized query constraint it satisfies.
    """
    if not constraints:
        return 0.0, []

    matched_labels = []

    for constraint in constraints:
        if game_matches_constraint(game, constraint):
            matched_labels.append(constraint["label"])

    score = len(matched_labels) / len(constraints)

    return score, matched_labels


def rank_games_by_metadata(games, constraints, top_k=10):
    """Score every game using metadata-only matching and return the best ones."""
    results = []

    for game in games:
        score, matched_labels = score_game_metadata(game, constraints)

        if score > 0:
            result = game.copy()
            result["metadata_score"] = round(score, 3)
            result["matched_metadata"] = matched_labels
            results.append(result)

    results.sort(
        key=lambda game: game["metadata_score"],
        reverse=True,
    )

    return results[:top_k]

def print_results(query, constraints, results):
    """Print detected query metadata and ranked metadata-only results."""
    print(f"\nMetadata-search results for: {query}")

    if not constraints:
        print(
            "\nNo supported metadata terms were detected. "
            "Try terms such as RPG, fantasy, single-player, PC, "
            "fighting, shooter, puzzle, co-op, or crafting."
        )
        return

    labels = ", ".join(constraint["label"] for constraint in constraints)
    print(f"Detected metadata constraints: {labels}\n")

    if not results:
        print("No games matched the detected metadata constraints.")
        return

    for rank, game in enumerate(results, start=1):
        matched = ", ".join(game["matched_metadata"])

        print(
            f"{rank}. {game['title']}\n"
            f"   Metadata score: {game['metadata_score']}\n"
            f"   Matched metadata: {matched}\n"
        )


def main():
    games = load_corpus()

    print(f"Loaded {len(games):,} games.")
    print("Type a game description, or type 'quit' to exit.")

    while True:
        query = input("\nSearch: ").strip()

        if query.lower() in {"quit", "exit"}:
            break

        constraints = extract_constraints(query)

        results = rank_games_by_metadata(
            games=games,
            constraints=constraints,
            top_k=10,
        )

        print_results(
            query=query,
            constraints=constraints,
            results=results,
        )

if __name__ == "__main__":
    main()