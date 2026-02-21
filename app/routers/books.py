from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, func
from app.database import get_db
from app.models.book import Book
from app.models.genre import Genre
from app.schemas.book import BookCreate, BookUpdate, BookOut
from decimal import Decimal

router = APIRouter(prefix="/books", tags=["Books"])

@router.get("/revenue", tags=["Revenue"])
def total_revenue(db: Session = Depends(get_db)):
    # sum(copies_sold * price)
    revenue = db.execute(
        select(func.coalesce(func.sum(Book.copies_sold * Book.price), 0))
    ).scalar_one()

    return {"total_revenue": float(revenue)}


def book_to_out(book: Book) -> BookOut:
    total_revenue = Decimal(book.copies_sold) * Decimal(book.price)
    return BookOut(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        published_date=book.published_date,
        price=Decimal(book.price),
        copies_available=book.copies_available,
        copies_sold=book.copies_sold,
        genre_id=book.genre_id,
        total_revenue=total_revenue,
    )


@router.post("", response_model=BookOut, status_code=201)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    # check genre exists
    genre = db.execute(select(Genre).where(Genre.id == payload.genre_id)).scalar_one_or_none()
    if not genre:
        raise HTTPException(status_code=400, detail="genre_id does not exist.")

    # check duplicate isbn
    existing = db.execute(select(Book).where(Book.isbn == payload.isbn)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="ISBN already exists.")

    book = Book(
        title=payload.title,
        author=payload.author,
        isbn=payload.isbn,
        published_date=payload.published_date,
        price=payload.price,
        copies_available=payload.copies_available,
        copies_sold=0,
        genre_id=payload.genre_id,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book_to_out(book)


@router.get("/{id}", response_model=BookOut)
def get_book(id: int, db: Session = Depends(get_db)):
    book = db.execute(select(Book).where(Book.id == id)).scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found.")
    return book_to_out(book)


@router.put("/{id}", response_model=BookOut)
def update_book(id: int, payload: BookUpdate, db: Session = Depends(get_db)):
    book = db.execute(select(Book).where(Book.id == id)).scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found.")

    genre = db.execute(select(Genre).where(Genre.id == payload.genre_id)).scalar_one_or_none()
    if not genre:
        raise HTTPException(status_code=400, detail="genre_id does not exist.")

    # ISBN conflict check
    isbn_conflict = db.execute(
        select(Book).where(and_(Book.isbn == payload.isbn, Book.id != id))
    ).scalar_one_or_none()

    if isbn_conflict:
        raise HTTPException(status_code=409, detail="ISBN already exists.")

    book.title = payload.title
    book.author = payload.author
    book.isbn = payload.isbn
    book.published_date = payload.published_date
    book.price = payload.price
    book.copies_available = payload.copies_available
    book.genre_id = payload.genre_id

    db.commit()
    db.refresh(book)
    return book_to_out(book)


@router.delete("/{id}", status_code=204)
def delete_book(id: int, db: Session = Depends(get_db)):
    book = db.execute(select(Book).where(Book.id == id)).scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found.")

    db.delete(book)
    db.commit()
    return


@router.get("", response_model=list[BookOut])
def list_books(
    db: Session = Depends(get_db),
    author: str | None = None,
    title: str | None = None,
    genre: int | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
):
    filters = []

    if author:
        filters.append(Book.author.ilike(f"%{author}%"))
    if title:
        filters.append(Book.title.ilike(f"%{title}%"))
    if genre:
        filters.append(Book.genre_id == genre)
    if min_price is not None:
        filters.append(Book.price >= min_price)
    if max_price is not None:
        filters.append(Book.price <= max_price)

    query = select(Book)
    if filters:
        query = query.where(and_(*filters))

    query = query.offset((page - 1) * page_size).limit(page_size)

    books = db.execute(query).scalars().all()
    return [book_to_out(b) for b in books]


@router.post("/{id}/sell", response_model=BookOut)
def sell_book(id: int, db: Session = Depends(get_db)):
    book = db.execute(select(Book).where(Book.id == id)).scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found.")

    if book.copies_available == 0:
        raise HTTPException(status_code=400, detail="No copies available to sell.")

    book.copies_available -= 1
    book.copies_sold += 1

    db.commit()
    db.refresh(book)
    return book_to_out(book)


# @router.get("/revenue", tags=["Revenue"])
# def total_revenue(db: Session = Depends(get_db)):
#     # sum(copies_sold * price)
#     revenue = db.execute(
#         select(func.coalesce(func.sum(Book.copies_sold * Book.price), 0))
#     ).scalar_one()

#     return {"total_revenue": float(revenue)}

