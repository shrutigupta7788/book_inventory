from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.database import Base, engine
from app.routers.books import router as books_router
from app.routers.genres import router as genres_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book Inventory Microservice")


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )


app.include_router(genres_router)
app.include_router(books_router)