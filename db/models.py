from sqlalchemy import (
    CheckConstraint,
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from db.database import Base


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)

    recipes = relationship("Recipe", back_populates="author")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    recipes = relationship("Recipe", back_populates="category")


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)

    recipe_associations = relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        passive_deletes=True,
    )


class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        UniqueConstraint("author_id", "title", name="uq_recipe_author_title"),
        CheckConstraint("prep_time > 0", name="ck_recipe_prep_time_positive"),
        CheckConstraint("servings > 0", name="ck_recipe_servings_positive"),
        CheckConstraint(
            "difficulty IN ('easy', 'medium', 'hard')",
            name="ck_recipe_difficulty_valid",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    instructions = Column(Text, nullable=False)
    prep_time = Column(Integer, nullable=False)
    servings = Column(Integer, nullable=False)
    difficulty = Column(String(20), nullable=False, server_default="medium")

    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False, index=True)
    category_id = Column(
        Integer,
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    author = relationship("Author", back_populates="recipes")
    category = relationship("Category", back_populates="recipes")
    ingredient_associations = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        UniqueConstraint(
            "recipe_id",
            "ingredient_id",
            name="uq_recipe_ingredient",
        ),
        CheckConstraint("quantity > 0", name="ck_recipe_ingredient_quantity_positive"),
        CheckConstraint(
            "unit IN ('g', 'ml', 'pcs')",
            name="ck_recipe_ingredient_unit_valid",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    ingredient_id = Column(
        Integer,
        ForeignKey("ingredients.id"),
        nullable=False,
        index=True,
    )
    quantity = Column(Float, nullable=False)
    unit = Column(String(10), nullable=False)

    recipe = relationship("Recipe", back_populates="ingredient_associations")
    ingredient = relationship("Ingredient", back_populates="recipe_associations")