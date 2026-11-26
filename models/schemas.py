from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

UnitType = Literal["g", "ml", "pcs"]
DifficultyType = Literal["easy", "medium", "hard"]


def _validate_non_empty_text(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must not be empty or whitespace only.")
    return value.strip()


# --- Author ---
class AuthorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Author name")


class AuthorCreate(AuthorBase):
    pass


class AuthorUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    email: Optional[EmailStr] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return _validate_non_empty_text(v, "Author name")


class AuthorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr


# --- Category ---
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Category name")


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Category name")


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


# --- Ingredient ---
class IngredientBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Ingredient name")


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Ingredient name")


class IngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


# --- Recipe ---
class RecipeBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    instructions: str = Field(..., min_length=1)
    prep_time: int = Field(..., gt=0)
    servings: int = Field(..., gt=0)
    author_id: int = Field(..., gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)
    difficulty: DifficultyType = Field(default="medium")

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Recipe title")

    @field_validator("instructions")
    @classmethod
    def validate_instructions(cls, v: str) -> str:
        return _validate_non_empty_text(v, "Recipe instructions")


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    instructions: Optional[str] = Field(default=None, min_length=1)
    prep_time: Optional[int] = Field(default=None, gt=0)
    servings: Optional[int] = Field(default=None, gt=0)
    author_id: Optional[int] = Field(default=None, gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)
    difficulty: Optional[DifficultyType] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return _validate_non_empty_text(v, "Recipe title")

    @field_validator("instructions")
    @classmethod
    def validate_instructions(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return _validate_non_empty_text(v, "Recipe instructions")


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    instructions: str
    prep_time: int
    servings: int
    author_id: int
    category_id: Optional[int] = None
    difficulty: DifficultyType


# --- Recipe <-> Ingredient ---
class RecipeIngredientCreate(BaseModel):
    ingredient_id: int = Field(..., gt=0)
    quantity: float = Field(..., gt=0)
    unit: UnitType


class RecipeIngredientUpdate(BaseModel):
    quantity: float = Field(..., gt=0)
    unit: UnitType


class RecipeIngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: UnitType


class ScaledRecipeResponse(BaseModel):
    recipe_id: int
    title: str
    original_servings: int
    target_servings: int
    prep_time: int
    instructions: str
    author_id: int
    category_id: Optional[int] = None
    ingredients: list[RecipeIngredientResponse]
    difficulty: DifficultyType