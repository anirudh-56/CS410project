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

def build_bm25_index(games):
    """
    Build a BM25 index from each game's combined searchable text.
    The text includes title, description, genres, themes, keywords, etc.
    """
    return ""

def search_games(query, games, bm25, top_k=10):
    """
    Return the highest-scoring games for a natural-language query.

    Each result retains the original game fields and gets a bm25_score field.
    """
    return ""

def print_results(query, results):
    """Print a compact, readable list for baseline testing."""
    return ""

def main():
    return ""

if __name__ == "__main__":
    main()