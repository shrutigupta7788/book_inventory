from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

# Database
from app.database import Base, engine

# Routers
from app.routers.books import router as books_router
from app.routers.genres import router as genres_router


# Create database tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(title="Book Inventory Microservice")


# Global Exception Handler
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )


# Include Routers
app.include_router(genres_router)
app.include_router(books_router)


# ==============================
# Run using: python main.py
# ==============================
if __name__ == "__main__":
    uvicorn.run(
        "main:app",       # file_name:app_instance
        host="127.0.0.1",
        port=8000,
        reload=True
    )