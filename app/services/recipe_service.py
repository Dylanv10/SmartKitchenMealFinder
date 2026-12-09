
import requests

API_BASE_URL = "https://www.themealdb.com/api/json/v1/1"


def search_recipes(ingredient):
    if not ingredient or not ingredient.strip():
        raise ValueError("An ingredient is required.")

    url = f"{API_BASE_URL}/filter.php"
    params = {"i": ingredient.strip()}

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as error:
        raise RuntimeError("The recipe service is currently unavailable.") from error

    meals = data.get("meals") or []

    return [
        {
            "id": meal["idMeal"],
            "title": meal["strMeal"],
            "thumbnail": meal["strMealThumb"],
            "source": "TheMealDB"
        }
        for meal in meals
    ]


def get_recipe_details(recipe_id):
    if not recipe_id:
        raise ValueError("A recipe ID is required.")

    url = f"{API_BASE_URL}/lookup.php"
    params = {"i": recipe_id}

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as error:
        raise RuntimeError("The recipe service is currently unavailable.") from error

    meals = data.get("meals") or []

    if not meals:
        return None

    meal = meals[0]
    ingredients = []

    for number in range(1, 21):
        ingredient = meal.get(f"strIngredient{number}")
        measure = meal.get(f"strMeasure{number}")

        if ingredient and ingredient.strip():
            ingredients.append({
                "name": ingredient.strip().lower(),
                "measure": (measure or "").strip()
            })

    return {
        "id": meal["idMeal"],
        "title": meal["strMeal"],
        "category": meal.get("strCategory"),
        "area": meal.get("strArea"),
        "instructions": meal.get("strInstructions"),
        "thumbnail": meal.get("strMealThumb"),
        "source": "TheMealDB",
        "ingredients": ingredients,
        "recipe_link": meal.get("strSource") or meal.get("strYoutube")
    }
