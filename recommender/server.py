from pathlib import Path
import sys

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from recommender.backend import recommend

app = FastAPI()

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent

FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/assets",
    StaticFiles(directory=FRONTEND_DIR / "assets"),
    name="assets",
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


@app.get("/")
async def root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{path:path}")
async def react_router(path: str):
    return FileResponse(FRONTEND_DIR / "index.html")