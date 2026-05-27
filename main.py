"""Main FastAPI application for AI English Learner."""

import asyncio
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel

from models import init_db, get_db, Word, WordReview, ArxivPaper
from vocabulary import (
    AI_VOCABULARY,
    SpacedRepetition,
    init_vocabulary,
    get_word_statistics,
)
from arxiv_service import ArxivService, init_sample_papers


# Pydantic models for request/response
class ReviewRequest(BaseModel):
    word_id: int
    quality: int  # 0-5


class WordResponse(BaseModel):
    id: int
    english: str
    chinese: str
    category: str
    example_sentence: str | None
    difficulty: int

    class Config:
        from_attributes = True


class ReviewResponse(BaseModel):
    word: WordResponse
    next_review: datetime
    interval: int
    repetitions: int


# Create FastAPI app
app = FastAPI(
    title="AI English Learner",
    description="Learn AI/ML English vocabulary with spaced repetition",
    version="1.0.0",
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
async def startup_event():
    """Initialize database and vocabulary on startup."""
    init_db()
    db = next(get_db())
    init_vocabulary(db)
    # Try to fetch sample papers (non-blocking)
    try:
        await init_sample_papers(db)
    except Exception:
        pass  # Silently fail if no internet


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    """Home page with dashboard."""
    stats = get_word_statistics(db)
    due_words = SpacedRepetition.get_due_words(db, limit=5)
    recent_papers = db.query(ArxivPaper).order_by(ArxivPaper.fetched_at.desc()).limit(5).all()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "stats": stats,
            "due_words": due_words,
            "recent_papers": recent_papers,
        },
    )


@app.get("/learn", response_class=HTMLResponse)
async def learn_page(request: Request, db: Session = Depends(get_db)):
    """Learning page - study new words."""
    # Get words not yet reviewed
    reviewed_word_ids = db.query(WordReview.word_id).subquery()
    new_words = (
        db.query(Word)
        .filter(~Word.id.in_(db.query(reviewed_word_ids.c.word_id)))
        .limit(10)
        .all()
    )

    return templates.TemplateResponse(
        "learn.html",
        {"request": request, "words": new_words},
    )


@app.get("/review", response_class=HTMLResponse)
async def review_page(request: Request, db: Session = Depends(get_db)):
    """Review page - practice due words."""
    due_words = SpacedRepetition.get_due_words(db, limit=20)
    return templates.TemplateResponse(
        "review.html",
        {"request": request, "words": due_words},
    )


@app.get("/papers", response_class=HTMLResponse)
async def papers_page(request: Request, db: Session = Depends(get_db)):
    """Papers page - browse arxiv papers."""
    papers = db.query(ArxivPaper).order_by(ArxivPaper.fetched_at.desc()).limit(20).all()
    return templates.TemplateResponse(
        "papers.html",
        {"request": request, "papers": papers},
    )


@app.get("/vocabulary", response_class=HTMLResponse)
async def vocabulary_page(
    request: Request,
    category: str = None,
    db: Session = Depends(get_db),
):
    """Vocabulary reference page."""
    if category:
        words = db.query(Word).filter(Word.category == category).all()
    else:
        words = db.query(Word).all()

    categories = db.query(Word.category).distinct().all()
    categories = [c[0] for c in categories]

    return templates.TemplateResponse(
        "vocabulary.html",
        {
            "request": request,
            "words": words,
            "categories": categories,
            "selected_category": category,
        },
    )


# API endpoints
@app.get("/api/words/due")
async def get_due_words(limit: int = 20, db: Session = Depends(get_db)):
    """Get words due for review."""
    words = SpacedRepetition.get_due_words(db, limit=limit)
    return [
        {
            "id": w.id,
            "english": w.english,
            "chinese": w.chinese,
            "category": w.category,
            "example_sentence": w.example_sentence,
        }
        for w in words
    ]


@app.post("/api/words/{word_id}/learn")
async def learn_word(word_id: int, db: Session = Depends(get_db)):
    """Mark a word as learned (start tracking it)."""
    word = db.query(Word).filter(Word.id == word_id).first()
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    existing = db.query(WordReview).filter(WordReview.word_id == word_id).first()
    if existing:
        return {"message": "Word already being tracked"}

    review = WordReview(word_id=word_id)
    db.add(review)
    db.commit()

    return {"message": "Word added to learning", "word_id": word_id}


@app.post("/api/review")
async def submit_review(review: ReviewRequest, db: Session = Depends(get_db)):
    """Submit a review rating for a word."""
    word = db.query(Word).filter(Word.id == review.word_id).first()
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    if not 0 <= review.quality <= 5:
        raise HTTPException(status_code=400, detail="Quality must be 0-5")

    updated_review = SpacedRepetition.update_review(
        db=db,
        word_id=review.word_id,
        quality=review.quality,
    )

    return {
        "word_id": review.word_id,
        "next_review": updated_review.next_review.isoformat(),
        "interval": updated_review.interval,
        "repetitions": updated_review.repetitions,
        "ease_factor": updated_review.ease_factor,
    }


@app.get("/api/papers/fetch")
async def fetch_papers(category: str = "cs.AI", max_results: int = 10, db: Session = Depends(get_db)):
    """Fetch new papers from arxiv."""
    try:
        papers = await ArxivService.fetch_and_store_papers(
            db=db, category=category, max_results=max_results
        )
        return {"message": f"Fetched {len(papers)} papers", "papers": papers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/papers/{paper_id}/terms")
async def get_paper_terms(paper_id: int, db: Session = Depends(get_db)):
    """Extract AI/ML terms from a paper."""
    terms = ArxivService.get_paper_terms(db, paper_id)
    return {"paper_id": paper_id, "terms": terms}


@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get learning statistics."""
    return get_word_statistics(db)


@app.get("/api/categories")
async def get_categories(db: Session = Depends(get_db)):
    """Get all word categories."""
    categories = db.query(Word.category).distinct().all()
    return [c[0] for c in categories]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
