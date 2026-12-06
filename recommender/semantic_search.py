"""
Semantic-search baseline for the Video Game Recommendation System.

Run from the repository root:
    python recommender/semantic_search.py
"""

import hashlib
import json
import os
from pathlib import Path

# Configure native libraries before importing Torch through SentenceTransformer.
# This avoids a macOS CPU-threading crash seen with this project environment.
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
THREAD_COUNT = int(os.environ.get("SEMANTIC_TORCH_THREADS", "1"))
os.environ.setdefault("OMP_NUM_THREADS", str(THREAD_COUNT))
os.environ.setdefault("MKL_NUM_THREADS", str(THREAD_COUNT))

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CORPUS_PATH = PROJECT_ROOT / "data" / "corpus.json"

INDEX_DIRECTORY = PROJECT_ROOT / "data" / "indices"
INDEX_PATH = INDEX_DIRECTORY / "semantic_index.faiss"
MANIFEST_PATH = INDEX_DIRECTORY / "semantic_index_manifest.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_DIR = PROJECT_ROOT / "data" / "models" / "all-MiniLM-L6-v2"

def configure_torch_threads():
    """Configure CPU threads for stable local embedding inference."""
    torch.set_num_threads(THREAD_COUNT)

    try:
        torch.set_num_interop_threads(THREAD_COUNT)
    except RuntimeError:
        # PyTorch only permits this setting before inter-op work begins.
        pass

def load_corpus(corpus_path=CORPUS_PATH):
    """Load the searchable game corpus."""
    with open(corpus_path, "r", encoding="utf-8") as file:
        return json.load(file)


def corpus_fingerprint(games):
    """
    Create a fingerprint of the game texts.

    This lets the program know when corpus.json changed and the FAISS
    index needs to be rebuilt.
    """
    hasher = hashlib.sha256()

    for game in games:
        hasher.update(str(game["doc_id"]).encode("utf-8"))
        hasher.update(game["text"].encode("utf-8"))

    return hasher.hexdigest()


def build_semantic_index(games, model):
    """
    Encode all game texts and store their normalized embeddings in FAISS.

    Because vectors are normalized, inner-product similarity is equivalent
    to cosine similarity.
    """
    documents = [game["text"] for game in games]

    embeddings = model.encode(
        documents,
        batch_size=64,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    embeddings = np.ascontiguousarray(
        embeddings,
        dtype=np.float32,
    )

    embedding_dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(embedding_dimension)
    index.add(embeddings)

    return index

def save_index(index, games):
    """Save the FAISS index and details needed to validate it later."""
    INDEX_DIRECTORY.mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(INDEX_PATH))

    manifest = {
        "model_name": MODEL_NAME,
        "game_count": len(games),
        "corpus_fingerprint": corpus_fingerprint(games),
    }

    with open(MANIFEST_PATH, "w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=2)

def load_cached_index(games):
    """
    Return the existing index only if it matches the current corpus and model.
    Otherwise return None.
    """

    if not INDEX_PATH.exists() or not MANIFEST_PATH.exists():
        return None

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    index_is_current = (
        manifest.get("model_name") == MODEL_NAME
        and manifest.get("game_count") == len(games)
        and manifest.get("corpus_fingerprint") == corpus_fingerprint(games)
    )

    if not index_is_current:
        return None

    return faiss.read_index(str(INDEX_PATH))

def get_or_build_index(games, model):
    """Load a valid saved index, or create and save a new one."""

    index = load_cached_index(games)

    if index is not None:
        print("Loaded existing FAISS semantic index.")
        return index

    print("Building semantic index. This may take several minutes...")
    index = build_semantic_index(games, model)
    save_index(index, games)

    print("Semantic index saved.")
    return index

def search_games(query, games, model, index, top_k=10):
    """Return the most semantically similar games for a user query."""

    if not query.strip():
        return []

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    query_embedding = np.ascontiguousarray(
        query_embedding,
        dtype=np.float32,
    )

    number_of_results = min(top_k, len(games))

    scores, indices = index.search(
        query_embedding,
        number_of_results,
    )

    results = []

    for score, index_position in zip(scores[0], indices[0]):
        if index_position == -1:
            continue

        game = games[index_position].copy()
        game["semantic_score"] = round(float(score), 3)
        results.append(game)

    return results


def print_results(query, results):
    """Print a readable summary of semantic-search results."""

    print(f"\nSemantic-search results for: {query}\n")

    if not results:
        print("No query was entered.")
        return

    for rank, game in enumerate(results, start=1):
        metadata = game.get("metadata", {})
        genres = ", ".join(metadata.get("genres", [])) or "Not listed"

        print(
            f"{rank}. {game['title']}\n"
            f"   Semantic score: {game['semantic_score']}\n"
            f"   Genres: {genres}\n"
        )

def main():
    games = load_corpus()

    print(f"Loaded {len(games):,} games.")
    print(f"Loading embedding model: {MODEL_NAME}")

    configure_torch_threads()

    model = SentenceTransformer(
        str(MODEL_DIR),
        device="cpu",
        local_files_only=True,
    )
    index = get_or_build_index(games, model)

    print("Type a game description, or type 'quit' to exit.")

    while True:
        query = input("\nSearch: ").strip()

        if query.lower() in {"quit", "exit"}:
            break

        results = search_games(
            query=query,
            games=games,
            model=model,
            index=index,
            top_k=10,
        )

        print_results(query, results)


if __name__ == "__main__":
    main()
