from app import crud
from app.external_api import (
    search_external_books,
    get_external_book,
    prepare_book_for_import
)
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import BookModel
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
class BookRequest(BaseModel):
    title: str = Field(min_length = 1, max_length = 100)
    author: str = Field(min_length = 1, max_length = 100)
    cover_url: str | None = None
    first_publish_year: int | None = None
class StatusUpdate(BaseModel):
    status: Literal["Want to Read", "Currently Reading", "Completed"]
class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    status: str
    cover_url: str | None = None
    first_publish_year: int | None = None
    external_id: str | None = None

class BookImportRequest(BaseModel):
    external_id: str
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
def create_book(book: BookRequest, db: Session = Depends(get_db)):
    return crud.create_book(
        db=db,
        title=book.title,
        author=book.author,
        cover_url=book.cover_url,
        first_publish_year=book.first_publish_year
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


@app.get("/external-books")
def get_external_books(title: str):
    return search_external_books(title)

@app.get("/external-books/details")
def get_book_details(external_id: str):
    return get_external_book(external_id)

@app.post("/books/import", response_model=BookResponse)
def import_book(
    request: BookImportRequest,
    db: Session = Depends(get_db)
):
    book = prepare_book_for_import(request.external_id)

    existing_book = crud.find_existing_book(
        db=db,
        external_id=request.external_id
    )

    if existing_book:
        raise HTTPException(
            status_code=400,
            detail="Book already exists in the library"
        )

    return crud.create_book(
        db=db,
        title=book["title"],
        author=book["author"],
        cover_url=book["cover_url"],
        first_publish_year=book["first_publish_year"],
        external_id=request.external_id
    )

@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    book = crud.get_book_by_id(db=db, book_id=book_id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):

    result = crud.delete_book(db, book_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return {"message": "Book deleted successfully"}