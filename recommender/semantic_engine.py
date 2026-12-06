"""
Semantic retrieval utilities for hybrid search.
"""

import os

# Configure native libraries before importing Torch.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

THREAD_COUNT = int(
    os.environ.get(
        "SEMANTIC_TORCH_THREADS",
        "1",
    )
)

os.environ.setdefault(
    "OMP_NUM_THREADS",
    str(THREAD_COUNT),
)

os.environ.setdefault(
    "MKL_NUM_THREADS",
    str(THREAD_COUNT),
)

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from recommender.semantic_search import (
    MODEL_NAME,
    MODEL_DIR,
    get_or_build_index,
    load_corpus,
)


def configure_torch_threads():
    torch.set_num_threads(
        THREAD_COUNT
    )

    try:
        torch.set_num_interop_threads(
            THREAD_COUNT
        )
    except RuntimeError:
        pass


configure_torch_threads()

GAMES = load_corpus()

MODEL = SentenceTransformer(
    str(MODEL_DIR),
    device="cpu",
    local_files_only=True,
)

INDEX = get_or_build_index(
    GAMES,
    MODEL,
)


def semantic_search(query):
    query_embedding = MODEL.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    query_embedding = np.ascontiguousarray(
        query_embedding,
        dtype=np.float32,
    )

    scores, indices = INDEX.search(
        query_embedding,
        min(10, len(GAMES)),
    )

    results = []

    for score, game_index in zip(
        scores[0],
        indices[0],
    ):
        if game_index == -1:
            continue

        results.append(
            {
                "doc_id": GAMES[game_index]["doc_id"],
                "semantic_score": float(score),
            }
        )

    return results