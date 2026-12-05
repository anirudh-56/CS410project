"""
Runs semantic retrieval in a separate process for hybrid search.
"""

import json
import os
import sys
from pathlib import Path

# Configure native libraries before importing Torch through SentenceTransformer.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
THREAD_COUNT = int(os.environ.get("SEMANTIC_TORCH_THREADS", "1"))
os.environ.setdefault("OMP_NUM_THREADS", str(THREAD_COUNT))
os.environ.setdefault("MKL_NUM_THREADS", str(THREAD_COUNT))

import numpy as np
from sentence_transformers import SentenceTransformer
import torch

from semantic_search import MODEL_NAME, get_or_build_index, load_corpus


def configure_torch_threads():
    """Configure CPU threads for stable local embedding inference."""
    torch.set_num_threads(THREAD_COUNT)

    try:
        torch.set_num_interop_threads(THREAD_COUNT)
    except RuntimeError:
        pass


def main():
    query = sys.argv[1]
    output_path = Path(sys.argv[2])

    configure_torch_threads()

    games = load_corpus()

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu",
        local_files_only=True,
    )
    index = get_or_build_index(games, model)

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    query_embedding = np.ascontiguousarray(
        query_embedding,
        dtype=np.float32,
    )

    scores, indices = index.search(
        query_embedding,
        min(10, len(games)),
    )

    results = []

    for score, game_index in zip(scores[0], indices[0]):
        if game_index != -1:
            results.append(
                {
                    "doc_id": games[game_index]["doc_id"],
                    "semantic_score": float(score),
                }
            )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(results, file)


if __name__ == "__main__":
    main()
