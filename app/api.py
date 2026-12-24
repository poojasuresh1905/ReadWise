from app import crud
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import BookModel
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
class BookRequest(BaseModel):
    title: str = Field(min_length = 1, max_length = 100)
    author: str = Field(min_length = 1, max_length = 100)
class StatusUpdate(BaseModel):
    status: Literal["Want to Read", "Currently Reading", "Completed"]
class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    status: str
app = FastAPI()


@app.get("/health")
def health_check():
    return {"status": "ReadWise backend is running"}


@app.get("/books", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    return crud.get_books(db)


@app.get("/books/search", response_model=list[BookResponse])
def search_books(title: str, db: Session = Depends(get_db)):
    return crud.search_books(db, title)


@app.post("/books", response_model=BookResponse)
def add_book(book: BookRequest, db: Session = Depends(get_db)):
    return crud.create_book(
        db=db,
        title=book.title,
        author=book.author
    )


@app.patch("/books/{book_id}", response_model=BookResponse)
def update_book_status(
    book_id: int,
    update: StatusUpdate,
    db: Session = Depends(get_db)
):
    book = crud.update_book_status(db, book_id, update.status)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):

    book = db.query(BookModel).filter(
        BookModel.id == book_id
    ).first()

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):

    result = crud.delete_book(db, book_id)

    if result == False:
        raise HTTPException(status_code=404, detail="Book not found")

    return {"message": "Book deleted successfully"}