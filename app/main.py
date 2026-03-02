from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .schemas import RecommendRequest, RecommendResponse, RecommendedAssessment
from .jd_utils import is_url, fetch_url_text
from .service import RecommendationService, get_signals

app = FastAPI(
    title="SHL Assessment Recommendation System",
    version="2.0.0",
    description="SHL take-home: recommend relevant Individual Test Solutions from SHL catalogue."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_service: RecommendationService | None = None

def get_service() -> RecommendationService:
    global _service
    if _service is None:
        try:
            _service = RecommendationService.from_catalogue_csv(settings.CATALOGUE_PATH)
        except FileNotFoundError:
            raise HTTPException(
                status_code=500,
                detail=f"Catalogue not found at {settings.CATALOGUE_PATH}. Run scraper or place the CSV there."
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load catalogue: {e}")
    return _service

@app.get("/health")
def health():
    # As per Appendix 2 example
    return {"status": "healthy"}

@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    query = (req.query or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="query must be a non-empty string")

    # If input is a URL, fetch JD text
    query_text = query
    if is_url(query):
        try:
            text = fetch_url_text(query)
            query_text = text[: settings.MAX_JD_CHARS]
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to fetch URL content: {e}")

    service = get_service()
    signals = get_signals(query_text, settings.GEMINI_API_KEY, settings.GEMINI_MODEL)

    # Must return at most 10, minimum 1
    top_k = max(1, min(settings.DEFAULT_TOP_K, 10))
    df = service.recommend(query_text=query_text, top_k=top_k, signals=signals)

    recs = []
    for _, row in df.iterrows():
        recs.append(RecommendedAssessment(
            url=row["url"],
            name=str(row["name"]),
            adaptive_support=str(row["adaptive_support"]),
            description=str(row["description"]),
            duration=int(row["duration"]),
            remote_support=str(row["remote_support"]),
            test_type=[t.strip() for t in str(row["test_type"]).split(",") if t.strip()],
        ))

    return RecommendResponse(recommended_assessments=recs)

@app.post("/reload")
def reload_catalogue():
    """Reloads catalogue and rebuilds index."""
    global _service
    _service = None
    _ = get_service()
    return {"status": "reloaded", "catalogue_path": settings.CATALOGUE_PATH}
