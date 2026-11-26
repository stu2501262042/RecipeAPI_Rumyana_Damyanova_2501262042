from sqlalchemy import func
from sqlalchemy.orm import Session

from db.models import Ingredient, RecipeIngredient
from exceptions import ConflictException, NotFoundException
from models.schemas import IngredientCreate, IngredientUpdate


def get_all_ingredients(db: Session) -> list[Ingredient]:
    return db.query(Ingredient).order_by(Ingredient.id).all()


def get_ingredient_by_id(db: Session, ingredient_id: int) -> Ingredient:
    ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ingredient:
        raise NotFoundException(f"Ingredient with id {ingredient_id} not found.")
    return ingredient


def create_ingredient(db: Session, ingredient_data: IngredientCreate) -> Ingredient:
    normalized_name = ingredient_data.name.strip()

    existing = (
        db.query(Ingredient)
        .filter(func.lower(Ingredient.name) == normalized_name.lower())
        .first()
    )
    if existing:
        raise ConflictException(f"Ingredient '{normalized_name}' already exists.")

    ingredient = Ingredient(name=normalized_name)
    db.add(ingredient)
    db.commit()
    db.refresh(ingredient)
    return ingredient


def update_ingredient(
    db: Session, ingredient_id: int, ingredient_data: IngredientUpdate
) -> Ingredient:
    ingredient = get_ingredient_by_id(db, ingredient_id)
    normalized_name = ingredient_data.name.strip()

    existing = (
        db.query(Ingredient)
        .filter(
            func.lower(Ingredient.name) == normalized_name.lower(),
            Ingredient.id != ingredient_id,
        )
        .first()
    )
    if existing:
        raise ConflictException(f"Ingredient '{normalized_name}' already exists.")

    ingredient.name = normalized_name
    db.commit()
    db.refresh(ingredient)
    return ingredient


def delete_ingredient(db: Session, ingredient_id: int) -> None:
    ingredient = get_ingredient_by_id(db, ingredient_id)

    in_use = (
        db.query(RecipeIngredient.id)
        .filter(RecipeIngredient.ingredient_id == ingredient_id)
        .first()
        is not None
    )
    if in_use:
        raise ConflictException(
            f"Cannot delete ingredient with id {ingredient_id} because it is used in a recipe."
        )

    db.delete(ingredient)
    db.commit()