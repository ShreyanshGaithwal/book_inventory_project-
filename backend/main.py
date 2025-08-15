from fastapi import FastAPI, HTTPException, Depends
from typing import List
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
from models import BookCreate, BookResponse
from fastapi.middleware.cors import CORSMiddleware

# SQLAlchemy Book table
class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    author = Column(String)
    genre = Column(String)
    price = Column(Float)

# Create all tables in database
Base.metadata.create_all(bind=engine)

# FastAPI app instance
app = FastAPI()

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency for getting DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---- CRUD Endpoints ----

# GET all books
@app.get("/books", response_model=List[BookResponse])
def list_books(db: Session = Depends(get_db)):
    return db.query(Book).all()

# POST add new book
@app.post("/books", response_model=BookResponse)
def add_book(book: BookCreate, db: Session = Depends(get_db)):
    new_book = Book(**book.dict())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

# PUT update book
@app.put("/books/{book_id}", response_model=BookResponse)
def update_book(book_id: int, updated: BookCreate, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    for key, value in updated.dict().items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book

# DELETE remove book
@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
    return {"message": "Book deleted"}
