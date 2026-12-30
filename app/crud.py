from sqlalchemy.orm import Session
from app.models import BookModel, UserModel
from app.security import hash_password

def create_book(
    db: Session,
    title: str,
    author: str,
    cover_url: str | None = None,
    first_publish_year: int | None = None,
    external_id: str | None = None,
    user_id: int | None = None
):
    new_book = BookModel(
        title=title,
        author=author,
        status="Want to Read",
        cover_url=cover_url,
        first_publish_year=first_publish_year,
        external_id=external_id,
        user_id=user_id
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book

def get_books(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 10
):
    return db.query(BookModel).filter(
        BookModel.user_id == user_id
    ).order_by(
        BookModel.id
    ).offset(skip).limit(limit).all()

def search_books(db: Session, title: str, user_id: int):
    return db.query(BookModel).filter(
        BookModel.title.ilike(f"%{title}%"),
        BookModel.user_id == user_id
    ).all()

def update_book_status(
    db: Session,
    book_id: int,
    status: str,
    user_id: int
):
    book = db.query(BookModel).filter(
        BookModel.id == book_id,
        BookModel.user_id == user_id
    ).first()

    if book is None:
        return None

    book.status = status

    db.commit()
    db.refresh(book)

    return book

def find_existing_book(
    db: Session,
    external_id: str,
    user_id: int
):
    return db.query(BookModel).filter(
        BookModel.external_id == external_id,
        BookModel.user_id == user_id
    ).first()

def get_book_by_id(db: Session, book_id: int, user_id: int):
    return db.query(BookModel).filter(
        BookModel.id == book_id,
        BookModel.user_id == user_id
    ).first()

def delete_book(db: Session, book_id: int, user_id: int):
    book = get_book_by_id(db, book_id, user_id)

    if not book:
        return None

    db.delete(book)
    db.commit()

    return book

def find_existing_user(db: Session, username: str, email: str):
    return db.query(UserModel).filter(
        (UserModel.username == username) |
        (UserModel.email == email)
    ).first()


def create_user(db: Session, username: str, email: str, password: str):
    new_user = UserModel(
        username=username,
        email=email,
        hashed_password=hash_password(password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_user_by_email(db: Session, email: str):
    return db.query(UserModel).filter(
        UserModel.email == email
    ).first()