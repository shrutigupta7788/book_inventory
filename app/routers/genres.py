from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.database import get_db
from app.models.genre import Genre
from app.schemas.genre import GenreCreate, GenreOut

router = APIRouter(prefix="/genres", tags=["Genres"])


@router.post("", response_model=GenreOut, status_code=201)
def create_genre(payload: GenreCreate, db: Session = Depends(get_db)):
    existing = db.execute(select(Genre).where(Genre.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Genre already exists.")

    genre = Genre(name=payload.name)
    db.add(genre)
    db.commit()
    db.refresh(genre)
    return genre


@router.get("", response_model=list[GenreOut])
def list_genres(db: Session = Depends(get_db)):
    genres = db.execute(select(Genre)).scalars().all()
    return genres