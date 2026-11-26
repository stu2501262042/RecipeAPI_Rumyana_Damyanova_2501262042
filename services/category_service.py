from sqlalchemy import func
from sqlalchemy.orm import Session

from db.models import Category, Recipe
from exceptions import ConflictException, NotFoundException
from models.schemas import CategoryCreate, CategoryUpdate


def get_all_categories(db: Session) -> list[Category]:
    return db.query(Category).order_by(Category.id).all()


def get_category_by_id(db: Session, category_id: int) -> Category:
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise NotFoundException(f"Category with id {category_id} not found.")
    return category


def create_category(db: Session, category_data: CategoryCreate) -> Category:
    normalized_name = category_data.name.strip()

    existing = (
        db.query(Category)
        .filter(func.lower(Category.name) == normalized_name.lower())
        .first()
    )
    if existing:
        raise ConflictException(f"Category '{normalized_name}' already exists.")

    category = Category(name=normalized_name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(
    db: Session, category_id: int, category_data: CategoryUpdate
) -> Category:
    category = get_category_by_id(db, category_id)
    normalized_name = category_data.name.strip()

    existing = (
        db.query(Category)
        .filter(
            func.lower(Category.name) == normalized_name.lower(),
            Category.id != category_id,
        )
        .first()
    )
    if existing:
        raise ConflictException(f"Category '{normalized_name}' already exists.")

    category.name = normalized_name
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    category = get_category_by_id(db, category_id)

    db.query(Recipe).filter(Recipe.category_id == category_id).update(
        {Recipe.category_id: None}
    )
    db.delete(category)
    db.commit()