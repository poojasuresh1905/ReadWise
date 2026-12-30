from app import crud
from app.security import verify_password, create_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.security import verify_access_token
from app.models import UserModel
from app.external_api import (
    search_external_books,
    get_external_book,
    prepare_book_for_import, 
    recommend_books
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

class UserRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8)

class UserLoginRequest(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

app = FastAPI()

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    user_id = verify_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(UserModel).filter(
        UserModel.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user

@app.get("/health")
def health_check():
    return {"status": "ReadWise backend is running"}


@app.get("/books", response_model=list[BookResponse])
def get_books(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return crud.get_books(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )


@app.get("/books/search", response_model=list[BookResponse])
def search_books(
    title: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return crud.search_books(
        db=db,
        title=title,
        user_id=current_user.id
    )


@app.post("/books", response_model=BookResponse)
def create_book(
    book: BookRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return crud.create_book(
        db=db,
        title=book.title,
        author=book.author,
        cover_url=book.cover_url,
        first_publish_year=book.first_publish_year,
        user_id=current_user.id
    )


@app.patch("/books/{book_id}", response_model=BookResponse)
def update_book_status(
    book_id: int,
    update: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    book = crud.update_book_status(
        db=db,
        book_id=book_id,
        status=update.status,
        user_id=current_user.id
    )

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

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
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    book = prepare_book_for_import(request.external_id)

    existing_book = crud.find_existing_book(
        db=db,
        external_id=request.external_id,
        user_id=current_user.id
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
        external_id=request.external_id,
        user_id=current_user.id
    )

@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    book = crud.get_book_by_id(
        db=db,
        book_id=book_id,
        user_id=current_user.id
    )

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book

@app.delete("/books/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    result = crud.delete_book(
        db=db,
        book_id=book_id,
        user_id=current_user.id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return {"message": "Book deleted successfully"}

@app.get("/external-books/recommendations")
def get_recommendations(external_id: str):
    return recommend_books(external_id)

@app.post("/register", response_model=UserResponse, status_code=201)
def register_user(
    user: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    existing_user = crud.find_existing_user(
        db=db,
        username=user.username,
        email=user.email
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already registered"
        )

    return crud.create_user(
        db=db,
        username=user.username,
        email=user.email,
        password=user.password
    )

@app.post("/login", response_model=TokenResponse)
def login_user(
    user: UserLoginRequest,
    db: Session = Depends(get_db)
):
    existing_user = crud.get_user_by_email(db, user.email)

    if not existing_user or not verify_password(
        user.password, existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(existing_user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }