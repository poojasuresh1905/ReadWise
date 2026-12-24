from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class BookModel(Base):
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    author = Column(String(100), nullable=False)
    status = Column(String(30), default="Want to Read")
    cover_url = Column(String, nullable=True)
    first_publish_year = Column(Integer, nullable=True)
    external_id = Column(String, nullable=True)
    