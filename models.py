"""Database models for the AI English Learner application."""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

DATABASE_URL = "sqlite:///./data/vocabulary.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Word(Base):
    """Vocabulary word model."""
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, index=True)
    english = Column(String(100), unique=True, index=True, nullable=False)
    chinese = Column(String(200), nullable=False)
    phonetic = Column(String(100))
    category = Column(String(50))  # AI, ML, NLP, CV, etc.
    difficulty = Column(Integer, default=1)  # 1-5
    example_sentence = Column(Text)
    example_translation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    reviews = relationship("WordReview", back_populates="word")


class WordReview(Base):
    """Track word review history using spaced repetition."""
    __tablename__ = "word_reviews"

    id = Column(Integer, primary_key=True, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False)
    ease_factor = Column(Float, default=2.5)  # SM-2 algorithm ease factor
    interval = Column(Integer, default=1)  # days until next review
    repetitions = Column(Integer, default=0)
    next_review = Column(DateTime, default=datetime.utcnow)
    last_review = Column(DateTime)
    is_learning = Column(Boolean, default=True)

    word = relationship("Word", back_populates="reviews")


class ArxivPaper(Base):
    """Store fetched arxiv papers."""
    __tablename__ = "arxiv_papers"

    id = Column(Integer, primary_key=True, index=True)
    arxiv_id = Column(String(50), unique=True, index=True)
    title = Column(String(500), nullable=False)
    abstract = Column(Text)
    authors = Column(Text)
    categories = Column(String(200))
    published_at = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)


class LearningProgress(Base):
    """Track overall learning progress."""
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    words_learned = Column(Integer, default=0)
    words_reviewed = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    total_answers = Column(Integer, default=0)


def init_db():
    """Initialize the database."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
