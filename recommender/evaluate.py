"""Evaluate BM25 and hybrid retrieval against IGDB similar-game links.

The corpus must contain ``igdb_id`` and ``similar_game_ids`` fields. Those
fields are added when the IGDB data is re-fetched and the corpus is rebuilt.

Run from the repository root:
    python recommender/evaluate.py --max-games 10
"""

import argparse
from pathlib import Path

import numpy as np

from hybrid_search import BM25Index, hybrid_search, load_corpus, tokenize


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MAX_QUERY_TEXT_LENGTH = 1_500


def precision_at_k(retrieved_ids, relevant_ids, k):
    """Return the proportion of the first k results that are relevant."""
    if k <= 0:
        return 0.0

    return (
        len(set(retrieved_ids[:k]) & relevant_ids)
        / k
    )


def recall_at_k(retrieved_ids, relevant_ids, k):
    """Return the fraction of known relevant games found in the first k."""
    if not relevant_ids:
        return 0.0

    return (
        len(set(retrieved_ids[:k]) & relevant_ids)
        / len(relevant_ids)
    )


def build_ground_truth(corpus):
    """Map corpus positions to similar games that also exist in the corpus."""
    position_by_igdb_id = {
        game["igdb_id"]: position
        for position, game in enumerate(corpus)
        if game.get("igdb_id") is not None
    }

    ground_truth = {}

    for position, game in enumerate(corpus):
        similar_game_ids = game.get("similar_game_ids", [])

        relevant_positions = {
            position_by_igdb_id[similar_game_id]
            for similar_game_id in similar_game_ids
            if similar_game_id in position_by_igdb_id
        }

        if relevant_positions:
            ground_truth[position] = relevant_positions

    return ground_truth


def evaluation_query(game):
    """Create a bounded content query for one known game."""
    return f"{game['title']}\n{game['text'][:MAX_QUERY_TEXT_LENGTH]}"


def bm25_ranking(query, bm25, excluded_position, result_count):
    """Return ranked corpus positions from BM25, excluding the query game."""
    scores = bm25.get_scores(tokenize(query))
    scores[excluded_position] = -np.inf

    return np.argsort(scores)[::-1][:result_count].tolist()


def hybrid_ranking(query, corpus, bm25, excluded_position, result_count):
    """Return ranked corpus positions from hybrid search, excluding itself."""
    results, _, _ = hybrid_search(
        query=query,
        games=corpus,
        bm25=bm25,
        top_k=result_count + 1,
    )

    positions_by_doc_id = {
        game["doc_id"]: position
        for position, game in enumerate(corpus)
    }

    ranked_positions = [
        positions_by_doc_id[result["doc_id"]]
        for result in results
        if positions_by_doc_id[result["doc_id"]] != excluded_position
    ]

    return ranked_positions[:result_count]


def average_metric(values):
    """Return a safe mean for a possibly empty collection."""
    return sum(values) / len(values) if values else 0.0


def evaluate_method(method_name, eligible_positions, corpus, ground_truth, bm25, k_values):
    """Evaluate one retrieval method over every eligible IGDB game."""
    maximum_k = max(k_values)
    precision_scores = {k: [] for k in k_values}
    recall_scores = {k: [] for k in k_values}

    for completed, position in enumerate(eligible_positions, start=1):
        query = evaluation_query(corpus[position])

        if method_name == "BM25":
            ranking = bm25_ranking(
                query,
                bm25,
                position,
                maximum_k,
            )
        else:
            ranking = hybrid_ranking(
                query,
                corpus,
                bm25,
                position,
                maximum_k,
            )

        relevant_positions = ground_truth[position]

        for k in k_values:
            precision_scores[k].append(
                precision_at_k(
                    ranking,
                    relevant_positions,
                    k,
                )
            )

            recall_scores[k].append(
                recall_at_k(
                    ranking,
                    relevant_positions,
                    k,
                )
            )

        print(
            f"{method_name}: evaluated "
            f"{completed}/{len(eligible_positions)} games"
        )

    return {
        f"Precision@{k}": average_metric(precision_scores[k])
        for k in k_values
    } | {
        f"Recall@{k}": average_metric(recall_scores[k])
        for k in k_values
    }


def print_metrics(method_name, metrics):
    """Print metrics in a report-ready format."""
    print(f"\n{method_name} evaluation")

    for name, value in metrics.items():
        print(f"{name}: {value:.3f}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--max-games",
        type=int,
        default=10,
        help="Maximum eligible IGDB games to evaluate.",
    )

    parser.add_argument(
        "--skip-hybrid",
        action="store_true",
        help="Evaluate BM25 only.",
    )

    arguments = parser.parse_args()

    corpus = load_corpus()
    ground_truth = build_ground_truth(corpus)

    if not ground_truth:
        print(
            "No IGDB similar-game ground truth was found. "
            "Re-fetch IGDB data, then rerun merge_games.py and "
            "build_corpus.py before evaluating."
        )
        return

    eligible_positions = list(ground_truth)[:arguments.max_games]

    print(
        f"Evaluating {len(eligible_positions)} games with "
        f"IGDB similar-game ground truth."
    )

    bm25 = BM25Index(
        [game["text"] for game in corpus]
    )

    k_values = [5, 10]

    bm25_metrics = evaluate_method(
        "BM25",
        eligible_positions,
        corpus,
        ground_truth,
        bm25,
        k_values,
    )

    print_metrics("BM25", bm25_metrics)

    if not arguments.skip_hybrid:
        hybrid_metrics = evaluate_method(
            "Hybrid",
            eligible_positions,
            corpus,
            ground_truth,
            bm25,
            k_values,
        )

        print_metrics("Hybrid", hybrid_metrics)


if __name__ == "__main__":
    main()
