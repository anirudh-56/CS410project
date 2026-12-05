"""
Hybrid search for the Video Game Recommendation System.

Combines:
- BM25 lexical relevance
- Semantic similarity from a separate worker process
- Metadata matching
"""

import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np

from recommender.metadata_scoring import (
    extract_constraints,
    score_game_metadata,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.json"
SEMANTIC_WORKER_PATH = Path(__file__).resolve().parent / "semantic_worker.py"

BM25_WEIGHT = 0.40
SEMANTIC_WEIGHT = 0.40
METADATA_WEIGHT = 0.20


def load_corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


class BM25Index:
    """Minimal BM25 implementation for hybrid ranking."""

    def __init__(self, documents, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.document_count = len(documents)

        self.document_lengths = []
        self.term_frequencies = []
        document_frequencies = Counter()

        for document in documents:
            term_frequency = Counter(tokenize(document))

            self.document_lengths.append(
                sum(term_frequency.values())
            )

            self.term_frequencies.append(term_frequency)

            for term in term_frequency:
                document_frequencies[term] += 1

        self.average_document_length = (
            sum(self.document_lengths)
            / self.document_count
        )

        self.idf = {}

        for term, frequency in document_frequencies.items():
            self.idf[term] = math.log(
                1
                + (
                    self.document_count - frequency + 0.5
                )
                / (frequency + 0.5)
            )

    def get_scores(self, query_tokens):
        scores = np.zeros(
            self.document_count,
            dtype=np.float32,
        )

        for document_index, term_frequency in enumerate(
            self.term_frequencies
        ):
            document_length = self.document_lengths[
                document_index
            ]

            score = 0.0

            for term in query_tokens:
                if term not in term_frequency:
                    continue

                frequency = term_frequency[term]
                idf = self.idf.get(term, 0.0)

                numerator = frequency * (self.k1 + 1)

                denominator = (
                    frequency
                    + self.k1
                    * (
                        1
                        - self.b
                        + self.b
                        * document_length
                        / self.average_document_length
                    )
                )

                score += idf * numerator / denominator

            scores[document_index] = score

        return scores


def normalize_scores(scores):
    scores = np.asarray(scores, dtype=np.float32)

    minimum = scores.min()
    maximum = scores.max()

    if maximum == minimum:
        return np.zeros_like(scores)

    return (scores - minimum) / (maximum - minimum)


def get_semantic_scores(query, games):
    """
    Run semantic retrieval in a separate process and read results from
    a temporary JSON file.
    """
    with tempfile.NamedTemporaryFile(
        suffix=".json",
        delete=False,
    ) as temporary_file:
        result_path = temporary_file.name

    try:
        completed_process = subprocess.run(
            [
                sys.executable,
                str(SEMANTIC_WORKER_PATH),
                query,
                result_path,
            ],
            cwd=PROJECT_ROOT,
        )

        if completed_process.returncode != 0:
            raise RuntimeError(
                "Semantic worker failed with exit code "
                f"{completed_process.returncode}."
            )

        with open(result_path, "r", encoding="utf-8") as file:
            semantic_results = json.load(file)

    finally:
        Path(result_path).unlink(missing_ok=True)

    scores = np.zeros(
        len(games),
        dtype=np.float32,
    )

    document_position = {
        game["doc_id"]: index
        for index, game in enumerate(games)
    }

    for result in semantic_results:
        position = document_position[result["doc_id"]]

        scores[position] = result["semantic_score"]

    return scores


def get_metadata_scores(games, constraints):
    scores = []
    matches = []

    for game in games:
        score, matched_labels = score_game_metadata(
            game,
            constraints,
        )

        scores.append(score)
        matches.append(matched_labels)

    return (
        np.array(scores, dtype=np.float32),
        matches,
    )


def hybrid_search(query, games, bm25, top_k=10):
    if not query.strip():
        return [], [], (0.0, 0.0, 0.0)

    raw_bm25_scores = bm25.get_scores(
        tokenize(query)
    )

    raw_semantic_scores = get_semantic_scores(
        query,
        games,
    )

    constraints = extract_constraints(query)

    metadata_scores, metadata_matches = get_metadata_scores(
        games,
        constraints,
    )

    normalized_bm25 = normalize_scores(
        raw_bm25_scores
    )

    normalized_semantic = normalize_scores(
        raw_semantic_scores
    )

    if constraints:
        bm25_weight = BM25_WEIGHT
        semantic_weight = SEMANTIC_WEIGHT
        metadata_weight = METADATA_WEIGHT
    else:
        bm25_weight = 0.50
        semantic_weight = 0.50
        metadata_weight = 0.00

    final_scores = (
        bm25_weight * normalized_bm25
        + semantic_weight * normalized_semantic
        + metadata_weight * metadata_scores
    )

    ranked_indices = np.argsort(
        final_scores
    )[::-1][:top_k]

    results = []

    for game_index in ranked_indices:
        game = games[game_index].copy()

        game["hybrid_score"] = round(
            float(final_scores[game_index]),
            3,
        )

        game["bm25_normalized"] = round(
            float(normalized_bm25[game_index]),
            3,
        )

        game["semantic_normalized"] = round(
            float(normalized_semantic[game_index]),
            3,
        )

        game["metadata_score"] = round(
            float(metadata_scores[game_index]),
            3,
        )

        game["matched_metadata"] = metadata_matches[
            game_index
        ]

        results.append(game)

    return results, constraints, (
        bm25_weight,
        semantic_weight,
        metadata_weight,
    )


def print_results(query, results, constraints, weights):
    print(f"\nHybrid-search results for: {query}")

    print(
        "Weights: "
        f"BM25={weights[0]}, "
        f"semantic={weights[1]}, "
        f"metadata={weights[2]}"
    )

    if constraints:
        labels = ", ".join(
            constraint["label"]
            for constraint in constraints
        )

        print(f"Detected metadata constraints: {labels}")

    print()

    for rank, game in enumerate(results, start=1):
        matched_metadata = ", ".join(
            game["matched_metadata"]
        ) or "None"

        print(
            f"{rank}. {game['title']}\n"
            f"   Hybrid score: {game['hybrid_score']}\n"
            f"   Normalized BM25: "
            f"{game['bm25_normalized']}\n"
            f"   Normalized semantic: "
            f"{game['semantic_normalized']}\n"
            f"   Metadata score: "
            f"{game['metadata_score']}\n"
            f"   Matched metadata: "
            f"{matched_metadata}\n"
        )


def main():
    games = load_corpus()

    print(f"Loaded {len(games):,} games.")
    print("Building BM25 index...")

    bm25 = BM25Index(
        [game["text"] for game in games]
    )

    print("Type a game description, or type 'quit' to exit.")

    while True:
        query = input("\nSearch: ").strip()

        if query.lower() in {"quit", "exit"}:
            break

        results, constraints, weights = hybrid_search(
            query=query,
            games=games,
            bm25=bm25,
            top_k=10,
        )

        print_results(
            query=query,
            results=results,
            constraints=constraints,
            weights=weights,
        )


if __name__ == "__main__":
    main()