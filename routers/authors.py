from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from db.database import get_db
from models.schemas import AuthorCreate, AuthorResponse, AuthorUpdate, RecipeResponse
from services import author_service, recipe_service

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("", response_model=list[AuthorResponse])
def list_authors(db: Session = Depends(get_db)):
    return author_service.get_all_authors(db)


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)):
    return author_service.get_author_by_id(db, author_id)


@router.get("/{author_id}/recipes", response_model=list[RecipeResponse])
def list_author_recipes(author_id: int, db: Session = Depends(get_db)):
    return recipe_service.get_recipes_by_author(db, author_id)


@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(author_data: AuthorCreate, db: Session = Depends(get_db)):
    return author_service.create_author(db, author_data)


@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(
    author_id: int, author_data: AuthorUpdate, db: Session = Depends(get_db)
):
    return author_service.update_author(db, author_id, author_data)


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: int, db: Session = Depends(get_db)):
    author_service.delete_author(db, author_id)
    return None