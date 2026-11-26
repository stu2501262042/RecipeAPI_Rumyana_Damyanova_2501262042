from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from exceptions import ConflictException, NotFoundException
from routers import authors, categories, ingredients, recipes

app = FastAPI(title="Recipe Catalog API")


@app.exception_handler(NotFoundException)
async def not_found_exception_handler(request: Request, exc: NotFoundException):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.detail},
    )


@app.exception_handler(ConflictException)
async def conflict_exception_handler(request: Request, exc: ConflictException):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.detail},
    )


app.include_router(authors.router)
app.include_router(categories.router)
app.include_router(ingredients.router)
app.include_router(recipes.router)