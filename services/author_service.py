from sqlalchemy import func
from sqlalchemy.orm import Session

from db.models import Author, Recipe
from exceptions import ConflictException, NotFoundException
from models.schemas import AuthorCreate, AuthorUpdate


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def get_all_authors(db: Session) -> list[Author]:
    return db.query(Author).order_by(Author.id).all()


def get_author_by_id(db: Session, author_id: int) -> Author:
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise NotFoundException(f"Author with id {author_id} not found.")
    return author


def create_author(db: Session, author_data: AuthorCreate) -> Author:
    normalized_name = author_data.name.strip()
    normalized_email = _normalize_email(author_data.email)

    existing = (
        db.query(Author)
        .filter(func.lower(Author.email) == normalized_email)
        .first()
    )
    if existing:
        raise ConflictException(f"Author with email '{normalized_email}' already exists.")

    author = Author(name=normalized_name, email=normalized_email)
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


def update_author(db: Session, author_id: int, author_data: AuthorUpdate) -> Author:
    author = get_author_by_id(db, author_id)

    if author_data.name is not None:
        author.name = author_data.name.strip()

    if author_data.email is not None:
        normalized_email = _normalize_email(author_data.email)
        existing = (
            db.query(Author)
            .filter(
                func.lower(Author.email) == normalized_email,
                Author.id != author_id,
            )
            .first()
        )
        if existing:
            raise ConflictException(
                f"Author with email '{normalized_email}' already exists."
            )
        author.email = normalized_email

    db.commit()
    db.refresh(author)
    return author


def delete_author(db: Session, author_id: int) -> None:
    author = get_author_by_id(db, author_id)

    has_recipes = (
        db.query(Recipe.id).filter(Recipe.author_id == author_id).first() is not None
    )
    if has_recipes:
        raise ConflictException(
            f"Cannot delete author with id {author_id} because they have recipes."
        )

    db.delete(author)
    db.commit()