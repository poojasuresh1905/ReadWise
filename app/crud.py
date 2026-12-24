from sqlalchemy.orm import Session
from app.models import BookModel
def create_book(
    db: Session,
    title: str,
    author: str,
    cover_url: str | None = None,
    first_publish_year: int | None = None,
    external_id: str | None = None
):
    new_book = BookModel(
        title=title,
        author=author,
        status="Want to Read",
        cover_url=cover_url,
        first_publish_year=first_publish_year,
        external_id=external_id
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book

def get_books(db: Session):
    return db.query(BookModel).all()

def search_books(db: Session, title: str):
    return db.query(BookModel).filter(
        BookModel.title.ilike(f"%{title}%")
    ).all()

def update_book_status(db: Session, book_id: int, status: str):
    book = db.query(BookModel).filter(
        BookModel.id == book_id
    ).first()

    if book is None:
        return None

    book.status = status

    db.commit()
    db.refresh(book)

    return book

def delete_book(db: Session, book_id: int):

    book = db.query(BookModel).filter(
        BookModel.id == book_id
    ).first()

    if book is None:
        return False

    db.delete(book)
    db.commit()

    return True

def find_existing_book(db: Session, external_id: str):
    return db.query(BookModel).filter(
        BookModel.external_id == external_id
    ).first()

def get_book_by_id(db: Session, book_id: int):
    return db.query(BookModel).filter(
        BookModel.id == book_id
    ).first()

def delete_book(db: Session, book_id: int):
    book = get_book_by_id(db, book_id)

    if not book:
        return None

    db.delete(book)
    db.commit()

    return book