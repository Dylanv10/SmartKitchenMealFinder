
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.database import initialize_database, get_connection
from app.services.user_pantry_service import (
    create_user,
    get_user,
    update_user,
    delete_user,
    get_pantry,
    add_ingredient,
    remove_ingredient,
    update_preferences
)
from app.services.recipe_service import search_recipes
from app.services.meal_planner_service import recommend_meals


STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Smart Kitchen and Meal Finder",
    description="A REST API that recommends meals using ingredients in a user's pantry.",
    version="1.0.0",
    lifespan=lifespan
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# Request models

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)


class IngredientCreate(BaseModel):
    ingredient: str = Field(min_length=1, max_length=100)


class PantryUpdate(BaseModel):
    ingredients: list[str]


class PreferencesUpdate(BaseModel):
    dietary_preferences: str = ""
    disliked_ingredients: str = ""
    preferred_meals: str = ""


class RecommendationRequest(BaseModel):
    userId: int = Field(gt=0)
    mealType: str = "dinner"
    maxResults: int = Field(default=5, ge=1, le=20)


# Website homepage

@app.get("/")
def homepage():
    return FileResponse(STATIC_DIR / "index.html")


# User endpoints

@app.post("/users", status_code=201)
def create_new_user(user: UserCreate):
    try:
        user_id = create_user(user.name)
        return get_user(user_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/users/{user_id}")
def retrieve_user(user_id: int):
    user = get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    return user


@app.put("/users/{user_id}")
def edit_user(user_id: int, user: UserUpdate):
    if not get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    try:
        if not update_user(user_id, user.name):
            raise HTTPException(status_code=404, detail="User not found.")

        return get_user(user_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/users/{user_id}")
def remove_user(user_id: int):
    if not delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    return {"message": "User deleted successfully."}


# Pantry endpoints

@app.get("/users/{user_id}/pantry")
def retrieve_pantry(user_id: int):
    if not get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    return {
        "userId": user_id,
        "ingredients": get_pantry(user_id)
    }


@app.post("/users/{user_id}/pantry")
def create_pantry_ingredient(user_id: int, item: IngredientCreate):
    try:
        ingredients = add_ingredient(user_id, item.ingredient)
        return {
            "userId": user_id,
            "ingredients": ingredients
        }
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.put("/users/{user_id}/pantry")
def replace_pantry(user_id: int, pantry: PantryUpdate):
    if not get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    cleaned = []

    for ingredient in pantry.ingredients:
        if not ingredient.strip():
            raise HTTPException(
                status_code=400,
                detail="Ingredient names cannot be empty."
            )

        cleaned.append(ingredient.strip().lower())

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM pantry WHERE user_id = ?",
            (user_id,)
        )

        for ingredient in set(cleaned):
            connection.execute(
                "INSERT INTO pantry (user_id, ingredient) VALUES (?, ?)",
                (user_id, ingredient)
            )

        connection.commit()

    return {
        "userId": user_id,
        "ingredients": get_pantry(user_id)
    }


@app.delete("/users/{user_id}/pantry/{ingredient}")
def delete_pantry_ingredient(user_id: int, ingredient: str):
    if not get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    if not remove_ingredient(user_id, ingredient):
        raise HTTPException(status_code=404, detail="Ingredient not found.")

    return {
        "message": "Ingredient removed successfully.",
        "ingredients": get_pantry(user_id)
    }


# Preference endpoint

@app.put("/users/{user_id}/prefs")
def edit_preferences(user_id: int, preferences: PreferencesUpdate):
    if not get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")

    updated = update_preferences(
        user_id,
        preferences.dietary_preferences,
        preferences.disliked_ingredients,
        preferences.preferred_meals
    )

    if not updated:
        raise HTTPException(status_code=404, detail="User not found.")

    return {
        "message": "Preferences updated successfully.",
        "preferences": preferences.model_dump()
    }


# Recipe endpoint

@app.get("/recipes")
def retrieve_recipes(ingredient: str):
    try:
        recipes = search_recipes(ingredient)
        return {
            "ingredient": ingredient,
            "recipes": recipes
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))


# Meal recommendation endpoint

@app.post("/recommendations")
def get_recommendations(request: RecommendationRequest):
    try:
        recommendations = recommend_meals(
            request.userId,
            request.mealType,
            request.maxResults
        )

        return {
            "userId": request.userId,
            "mealType": request.mealType,
            "recommendations": recommendations
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))
