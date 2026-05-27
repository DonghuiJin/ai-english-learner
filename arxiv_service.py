"""Arxiv API integration for fetching AI/ML papers."""

import re
import httpx
from datetime import datetime
from xml.etree import ElementTree as ET
from sqlalchemy.orm import Session
from models import ArxivPaper, Word


# AI/ML相关分类
AI_CATEGORIES = [
    "cs.AI",   # Artificial Intelligence
    "cs.CL",   # Computation and Language (NLP)
    "cs.CV",   # Computer Vision
    "cs.LG",   # Machine Learning
    "cs.NE",   # Neural and Evolutionary Computing
    "stat.ML", # Machine Learning (Statistics)
]

# 常见AI/ML术语模式 - 用于从摘要中提取
TERM_PATTERNS = [
    r'\b(?:transformer|attention|self-attention|multi-head)\b',
    r'\b(?:neural network|deep learning|machine learning)\b',
    r'\b(?:fine-tuning|pre-training|transfer learning)\b',
    r'\b(?:reinforcement learning|supervised|unsupervised)\b',
    r'\b(?:gradient descent|backpropagation|optimization)\b',
    r'\b(?:overfitting|regularization|dropout)\b',
    r'\b(?:CNN|RNN|LSTM|GAN|VAE|BERT|GPT|LLM)\b',
    r'\b(?:tokenization|embedding|encoding)\b',
    r'\b(?:loss function|activation function|softmax)\b',
    r'\b(?:batch size|learning rate|epoch)\b',
    r'\b(?:inference|training|evaluation)\b',
    r'\b(?:benchmark|state-of-the-art|SOTA)\b',
    r'\b(?:zero-shot|few-shot|in-context)\b',
    r'\b(?:prompt|chain-of-thought|reasoning)\b',
    r'\b(?:hallucination|alignment|safety)\b',
    r'\b(?:diffusion|generative|discriminative)\b',
    r'\b(?:convolutional|recurrent|feedforward)\b',
    r'\b(?:feature extraction|dimensionality reduction)\b',
]


class ArxivService:
    """Service for fetching and processing arxiv papers."""

    BASE_URL = "http://export.arxiv.org/api/query"

    @staticmethod
    async def fetch_papers(
        category: str = "cs.AI",
        max_results: int = 10,
        search_query: str = None
    ) -> list[dict]:
        """
        Fetch papers from arxiv API.

        Args:
            category: Arxiv category (e.g., cs.AI, cs.CL)
            max_results: Maximum number of papers to fetch
            search_query: Optional search query

        Returns:
            List of paper dictionaries
        """
        query = f"cat:{category}"
        if search_query:
            query += f" AND all:{search_query}"

        params = {
            "search_query": query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(ArxivService.BASE_URL, params=params)
            response.raise_for_status()

        return ArxivService._parse_response(response.text)

    @staticmethod
    def _parse_response(xml_text: str) -> list[dict]:
        """Parse arxiv API XML response."""
        papers = []
        root = ET.fromstring(xml_text)

        # Define namespace
        ns = {"atom": "http://www.w3.org/2005/Atom"}

        for entry in root.findall("atom:entry", ns):
            paper = {
                "arxiv_id": entry.find("atom:id", ns).text.split("/abs/")[-1],
                "title": entry.find("atom:title", ns).text.strip().replace("\n", " "),
                "abstract": entry.find("atom:summary", ns).text.strip().replace("\n", " "),
                "authors": ", ".join([
                    author.find("atom:name", ns).text
                    for author in entry.findall("atom:author", ns)
                ]),
                "categories": ", ".join([
                    cat.get("term")
                    for cat in entry.findall("atom:category", ns)
                ]),
                "published_at": datetime.fromisoformat(
                    entry.find("atom:published", ns).text.replace("Z", "+00:00")
                ),
            }
            papers.append(paper)

        return papers

    @staticmethod
    def extract_terms(text: str) -> list[str]:
        """Extract AI/ML terms from text using pattern matching."""
        terms = set()
        text_lower = text.lower()

        for pattern in TERM_PATTERNS:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            terms.update(matches)

        return list(terms)

    @staticmethod
    async def fetch_and_store_papers(db: Session, category: str = "cs.AI", max_results: int = 10) -> list[dict]:
        """Fetch papers from arxiv and store in database."""
        papers = await ArxivService.fetch_papers(category=category, max_results=max_results)
        stored_papers = []

        for paper_data in papers:
            # Check if paper already exists
            existing = db.query(ArxivPaper).filter(
                ArxivPaper.arxiv_id == paper_data["arxiv_id"]
            ).first()

            if not existing:
                paper = ArxivPaper(
                    arxiv_id=paper_data["arxiv_id"],
                    title=paper_data["title"],
                    abstract=paper_data["abstract"],
                    authors=paper_data["authors"],
                    categories=paper_data["categories"],
                    published_at=paper_data["published_at"],
                )
                db.add(paper)
                stored_papers.append(paper_data)

        db.commit()
        return stored_papers

    @staticmethod
    def get_paper_terms(db: Session, paper_id: int) -> list[dict]:
        """Extract and match terms from a paper with vocabulary."""
        paper = db.query(ArxivPaper).filter(ArxivPaper.id == paper_id).first()
        if not paper:
            return []

        # Extract terms from abstract
        extracted_terms = ArxivService.extract_terms(paper.abstract)

        # Match with vocabulary database
        matched_words = []
        for term in extracted_terms:
            word = db.query(Word).filter(
                Word.english.ilike(f"%{term}%")
            ).first()

            if word:
                matched_words.append({
                    "english": word.english,
                    "chinese": word.chinese,
                    "category": word.category,
                    "example": word.example_sentence,
                })

        return matched_words


async def init_sample_papers(db: Session):
    """Fetch and store sample papers on startup."""
    existing_count = db.query(ArxivPaper).count()
    if existing_count > 0:
        return

    try:
        for category in ["cs.AI", "cs.CL", "cs.LG"]:
            await ArxivService.fetch_and_store_papers(
                db=db,
                category=category,
                max_results=5
            )
    except Exception as e:
        print(f"Warning: Could not fetch arxiv papers: {e}")
