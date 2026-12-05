"""
BM25 baseline for the Video Game Recommendation System.

Run from the repository root:
    pip install rank-bm25
    python recommender/bm25.py
"""

import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.json"

def tokenize(text):
    """
    Convert text into lowercase word tokens for BM25.

    Example:
        "Open-world RPG!" -> ["open", "world", "rpg"]
    """
    return re.findall(r"\b\w+\b", text.lower())


def load_corpus(corpus_path=CORPUS_PATH):
    """Load game documents produced by corpus_building/build_corpus.py."""
    with open(corpus_path, "r", encoding="utf-8") as file:
        return json.load(file)



def build_bm25_index(games):
    """
    Build a BM25 index from each game's combined searchable text.
    The text includes title, description, genres, themes, keywords, etc.
    """
    tokenized_documents = [
        tokenize(game["text"])
        for game in games
    ]
    return BM25Okapi(tokenized_documents)

def search_games(query, games, bm25, top_k=10):
    """
    Return the highest-scoring games for a natural-language query.

    Each result retains the original game fields and gets a bm25_score field.
    """
    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True,
    )[:top_k]

    results = []

    for index in ranked_indices:
        game = games[index].copy()
        game["bm25_score"] = round(float(scores[index]), 3)
        results.append(game)

    return results

def print_results(query, results):
    """Print a compact, readable list for baseline testing."""
    print(f"\nResults for: {query}\n")

    if not results:
        print("No searchable terms were supplied.")
        return
    
    for rank, game in enumerate(results, start=1):
        metadata = game.get("metadata", {})
        genres = ", ".join(metadata.get("genres", [])) or "Not listed"

        print(
            f"{rank}. {game['title']}\n"
            f"   BM25 score: {game['bm25_score']}\n"
            f"   Genres: {genres}\n"
        )


def main():
    games = load_corpus()
    bm25 = build_bm25_index(games)

    print(f"Loaded {len(games):,} games.")
    print("Type a game description, or type 'quit' to exit.")

    while True:
        query = input("\nSearch: ").strip()

        if query.lower() in {"quit", "exit"}:
            break

        results = search_games(query=query, games=games, bm25=bm25, top_k=10)

        print_results(query, results)
    
if __name__ == "__main__":
    main()