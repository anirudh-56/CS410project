from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from recommender.backend import recommend

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/recommend")
def get_recommendations(
    q: str = Query(..., min_length=1),
    top_k: int = Query(10, ge=1, le=20),
):
    return {
        "query": q,
        "results": recommend(q, top_k),
    }