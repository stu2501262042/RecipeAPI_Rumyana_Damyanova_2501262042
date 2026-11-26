from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from db.database import get_db
from models.schemas import (
    RecipeCreate,
    RecipeIngredientCreate,
    RecipeIngredientResponse,
    RecipeIngredientUpdate,
    RecipeResponse,
    RecipeUpdate,
    ScaledRecipeResponse,
)
from services import recipe_service

MAX_SERVINGS = 92

router = APIRouter(prefix="/recipes", tags=["Recipes"])


@router.get("", response_model=list[RecipeResponse])
def list_recipes(
    title: Optional[str] = Query(default=None),
    category_id: Optional[int] = Query(default=None, gt=0),
    max_prep_time: Optional[int] = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    return recipe_service.get_all_recipes(
        db=db,
        title=title,
        category_id=category_id,
        max_prep_time=max_prep_time,
    )


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    return recipe_service.get_recipe_by_id(db, recipe_id)


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(recipe_data: RecipeCreate, db: Session = Depends(get_db)):
    return recipe_service.create_recipe(db, recipe_data)


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: int, recipe_data: RecipeUpdate, db: Session = Depends(get_db)
):
    return recipe_service.update_recipe(db, recipe_id, recipe_data)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe_service.delete_recipe(db, recipe_id)
    return None


@router.get(
    "/{recipe_id}/ingredients", response_model=list[RecipeIngredientResponse]
)
def list_recipe_ingredients(recipe_id: int, db: Session = Depends(get_db)):
    return recipe_service.get_recipe_ingredients(db, recipe_id)


@router.post(
    "/{recipe_id}/ingredients",
    response_model=RecipeIngredientResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_recipe_ingredient(
    recipe_id: int,
    data: RecipeIngredientCreate,
    db: Session = Depends(get_db),
):
    return recipe_service.add_ingredient_to_recipe(db, recipe_id, data)


@router.put(
    "/{recipe_id}/ingredients/{ingredient_id}",
    response_model=RecipeIngredientResponse,
)
def update_recipe_ingredient(
    recipe_id: int,
    ingredient_id: int,
    data: RecipeIngredientUpdate,
    db: Session = Depends(get_db),
):
    return recipe_service.update_recipe_ingredient(db, recipe_id, ingredient_id, data)


@router.delete(
    "/{recipe_id}/ingredients/{ingredient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_recipe_ingredient(
    recipe_id: int,
    ingredient_id: int,
    db: Session = Depends(get_db),
):
    recipe_service.remove_ingredient_from_recipe(db, recipe_id, ingredient_id)
    return None


@router.get("/{recipe_id}/scale", response_model=ScaledRecipeResponse)
def scale_recipe(
    recipe_id: int,
    servings: int = Query(..., gt=0, le=MAX_SERVINGS),
    db: Session = Depends(get_db),
):
    return recipe_service.get_scaled_recipe(db, recipe_id, servings)