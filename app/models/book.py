from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255), nullable=False, index=True)
    author = Column(String(255), nullable=False, index=True)

    isbn = Column(String(20), unique=True, nullable=False, index=True)

    published_date = Column(Date, nullable=False)

    price = Column(Numeric(10, 2), nullable=False)

    copies_available = Column(Integer, nullable=False)
    copies_sold = Column(Integer, nullable=False, default=0)

    genre_id = Column(Integer, ForeignKey("genres.id"), nullable=False)

    genre = relationship("Genre")