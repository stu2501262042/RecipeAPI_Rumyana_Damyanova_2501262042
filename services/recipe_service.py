from typing import Optional

from sqlalchemy import and_, func
from sqlalchemy.orm import Session, joinedload

from db.models import Author, Category, Ingredient, Recipe, RecipeIngredient
from exceptions import ConflictException, NotFoundException
from models.schemas import (
    RecipeCreate,
    RecipeIngredientCreate,
    RecipeIngredientResponse,
    RecipeIngredientUpdate,
    RecipeUpdate,
    ScaledRecipeResponse,
)


def _check_duplicate_recipe_title(
    db: Session,
    author_id: int,
    title: str,
    exclude_recipe_id: Optional[int] = None,
) -> None:
    query = db.query(Recipe).filter(
        Recipe.author_id == author_id,
        func.lower(Recipe.title) == title.strip().lower(),
    )
    if exclude_recipe_id is not None:
        query = query.filter(Recipe.id != exclude_recipe_id)

    if query.first() is not None:
        raise ConflictException(
            f"Author with id {author_id} already has a recipe with title '{title.strip()}'."
        )


def get_all_recipes(
    db: Session,
    title: Optional[str] = None,
    category_id: Optional[int] = None,
    max_prep_time: Optional[int] = None,
) -> list[Recipe]:
    filters = []

    if title is not None and title.strip():
        filters.append(func.lower(Recipe.title).contains(title.strip().lower()))

    if category_id is not None:
        filters.append(Recipe.category_id == category_id)

    if max_prep_time is not None:
        filters.append(Recipe.prep_time <= max_prep_time)

    query = db.query(Recipe)
    if filters:
        query = query.filter(and_(*filters))

    return query.order_by(Recipe.id).all()


def get_recipe_by_id(db: Session, recipe_id: int) -> Recipe:
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise NotFoundException(f"Recipe with id {recipe_id} not found.")
    return recipe


def get_recipes_by_author(db: Session, author_id: int) -> list[Recipe]:
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise NotFoundException(f"Author with id {author_id} not found.")

    return (
        db.query(Recipe)
        .filter(Recipe.author_id == author_id)
        .order_by(Recipe.id)
        .all()
    )


def create_recipe(db: Session, recipe_data: RecipeCreate) -> Recipe:
    author = db.query(Author).filter(Author.id == recipe_data.author_id).first()
    if not author:
        raise NotFoundException(f"Author with id {recipe_data.author_id} not found.")

    if recipe_data.category_id is not None:
        category = (
            db.query(Category).filter(Category.id == recipe_data.category_id).first()
        )
        if not category:
            raise NotFoundException(
                f"Category with id {recipe_data.category_id} not found."
            )

    normalized_title = recipe_data.title.strip()
    _check_duplicate_recipe_title(db, recipe_data.author_id, normalized_title)

    recipe = Recipe(
        title=normalized_title,
        instructions=recipe_data.instructions.strip(),
        prep_time=recipe_data.prep_time,
        servings=recipe_data.servings,
        author_id=recipe_data.author_id,
        category_id=recipe_data.category_id,
        difficulty=recipe_data.difficulty,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


def update_recipe(db: Session, recipe_id: int, recipe_data: RecipeUpdate) -> Recipe:
    recipe = get_recipe_by_id(db, recipe_id)

    target_author_id = (
        recipe_data.author_id if recipe_data.author_id is not None else recipe.author_id
    )
    if recipe_data.author_id is not None:
        author = db.query(Author).filter(Author.id == recipe_data.author_id).first()
        if not author:
            raise NotFoundException(
                f"Author with id {recipe_data.author_id} not found."
            )

    if recipe_data.category_id is not None:
        category = (
            db.query(Category).filter(Category.id == recipe_data.category_id).first()
        )
        if not category:
            raise NotFoundException(
                f"Category with id {recipe_data.category_id} not found."
            )

    target_title = (
        recipe_data.title.strip() if recipe_data.title is not None else recipe.title
    )
    _check_duplicate_recipe_title(
        db,
        author_id=target_author_id,
        title=target_title,
        exclude_recipe_id=recipe_id,
    )

    if recipe_data.title is not None:
        recipe.title = recipe_data.title.strip()
    if recipe_data.instructions is not None:
        recipe.instructions = recipe_data.instructions.strip()
    if recipe_data.prep_time is not None:
        recipe.prep_time = recipe_data.prep_time
    if recipe_data.servings is not None:
        recipe.servings = recipe_data.servings
    if recipe_data.author_id is not None:
        recipe.author_id = recipe_data.author_id
    if recipe_data.category_id is not None:
        recipe.category_id = recipe_data.category_id
    if recipe_data.difficulty is not None:
        recipe.difficulty = recipe_data.difficulty

    db.commit()
    db.refresh(recipe)
    return recipe


def delete_recipe(db: Session, recipe_id: int) -> None:
    recipe = get_recipe_by_id(db, recipe_id)
    db.delete(recipe)
    db.commit()


def get_recipe_ingredients(
    db: Session, recipe_id: int
) -> list[RecipeIngredientResponse]:
    recipe = (
        db.query(Recipe)
        .options(
            joinedload(Recipe.ingredient_associations).joinedload(
                RecipeIngredient.ingredient
            )
        )
        .filter(Recipe.id == recipe_id)
        .first()
    )
    if not recipe:
        raise NotFoundException(f"Recipe with id {recipe_id} not found.")

    return [
        RecipeIngredientResponse(
            ingredient_id=assoc.ingredient_id,
            ingredient_name=assoc.ingredient.name,
            quantity=assoc.quantity,
            unit=assoc.unit,
        )
        for assoc in recipe.ingredient_associations
    ]


def add_ingredient_to_recipe(
    db: Session, recipe_id: int, data: RecipeIngredientCreate
) -> RecipeIngredientResponse:
    recipe = get_recipe_by_id(db, recipe_id)

    ingredient = (
        db.query(Ingredient).filter(Ingredient.id == data.ingredient_id).first()
    )
    if not ingredient:
        raise NotFoundException(
            f"Ingredient with id {data.ingredient_id} not found."
        )

    existing = (
        db.query(RecipeIngredient)
        .filter(
            RecipeIngredient.recipe_id == recipe.id,
            RecipeIngredient.ingredient_id == ingredient.id,
        )
        .first()
    )
    if existing:
        raise ConflictException(
            f"Ingredient with id {ingredient.id} is already added to recipe with id {recipe.id}."
        )

    assoc = RecipeIngredient(
        recipe_id=recipe.id,
        ingredient_id=ingredient.id,
        quantity=data.quantity,
        unit=data.unit,
    )
    db.add(assoc)
    db.commit()
    db.refresh(assoc)

    return RecipeIngredientResponse(
        ingredient_id=ingredient.id,
        ingredient_name=ingredient.name,
        quantity=assoc.quantity,
        unit=assoc.unit,
    )


def update_recipe_ingredient(
    db: Session,
    recipe_id: int,
    ingredient_id: int,
    data: RecipeIngredientUpdate,
) -> RecipeIngredientResponse:
    get_recipe_by_id(db, recipe_id)

    assoc = (
        db.query(RecipeIngredient)
        .options(joinedload(RecipeIngredient.ingredient))
        .filter(
            RecipeIngredient.recipe_id == recipe_id,
            RecipeIngredient.ingredient_id == ingredient_id,
        )
        .first()
    )
    if not assoc:
        raise NotFoundException(
            f"Ingredient with id {ingredient_id} is not associated with recipe with id {recipe_id}."
        )

    assoc.quantity = data.quantity
    assoc.unit = data.unit
    db.commit()
    db.refresh(assoc)

    return RecipeIngredientResponse(
        ingredient_id=assoc.ingredient_id,
        ingredient_name=assoc.ingredient.name,
        quantity=assoc.quantity,
        unit=assoc.unit,
    )


def remove_ingredient_from_recipe(
    db: Session, recipe_id: int, ingredient_id: int
) -> None:
    get_recipe_by_id(db, recipe_id)

    assoc = (
        db.query(RecipeIngredient)
        .filter(
            RecipeIngredient.recipe_id == recipe_id,
            RecipeIngredient.ingredient_id == ingredient_id,
        )
        .first()
    )
    if not assoc:
        raise NotFoundException(
            f"Ingredient with id {ingredient_id} is not associated with recipe with id {recipe_id}."
        )

    db.delete(assoc)
    db.commit()


def get_scaled_recipe(
    db: Session, recipe_id: int, target_servings: int
) -> ScaledRecipeResponse:
    recipe = (
        db.query(Recipe)
        .options(
            joinedload(Recipe.ingredient_associations).joinedload(
                RecipeIngredient.ingredient
            )
        )
        .filter(Recipe.id == recipe_id)
        .first()
    )
    if not recipe:
        raise NotFoundException(f"Recipe with id {recipe_id} not found.")

    factor = target_servings / recipe.servings

    scaled_ingredients = [
        RecipeIngredientResponse(
            ingredient_id=assoc.ingredient_id,
            ingredient_name=assoc.ingredient.name,
            quantity=round(assoc.quantity * factor, 4),
            unit=assoc.unit,
        )
        for assoc in recipe.ingredient_associations
    ]

    return ScaledRecipeResponse(
        recipe_id=recipe.id,
        title=recipe.title,
        original_servings=recipe.servings,
        target_servings=target_servings,
        prep_time=recipe.prep_time,
        instructions=recipe.instructions,
        author_id=recipe.author_id,
        category_id=recipe.category_id,
        ingredients=scaled_ingredients,
        difficulty=recipe.difficulty,
    )