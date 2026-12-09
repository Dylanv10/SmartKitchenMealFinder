
from app.services.recipe_service import search_recipes, get_recipe_details
from app.services.user_pantry_service import get_pantry, get_user


def recommend_meals(user_id, meal_type="dinner", max_results=5):
    user = get_user(user_id)

    if not user:
        raise ValueError("User not found.")

    pantry = get_pantry(user_id)

    if not pantry:
        return []

    # Search the recipe API using each pantry ingredient.
    recipe_ids = set()
    recipes = []

    for ingredient in pantry:
        search_results = search_recipes(ingredient)

        for recipe in search_results:
            recipe_id = recipe["id"]

            if recipe_id not in recipe_ids:
                recipe_ids.add(recipe_id)
                recipes.append(recipe)

    recommendations = []

    disliked = [
        item.strip().lower()
        for item in (user["disliked_ingredients"] or "").split(",")
        if item.strip()
    ]

    preferences = [
        item.strip().lower()
        for item in (user["dietary_preferences"] or "").split(",")
        if item.strip()
    ]

    for recipe in recipes:
        details = get_recipe_details(recipe["id"])

        if not details:
            continue

        recipe_ingredients = [
            item["name"].lower()
            for item in details["ingredients"]
        ]

        # Avoid recipes containing disliked ingredients.
        if any(
            disliked_item in recipe_ingredients
            for disliked_item in disliked
        ):
            continue

        # Check dietary preferences using available ingredient information.
        if any(
            preference in recipe_ingredients
            for preference in preferences
        ):
            continue

        matched = [
            ingredient for ingredient in pantry
            if any(
                ingredient.lower() in recipe_ingredient
                or recipe_ingredient in ingredient.lower()
                for recipe_ingredient in recipe_ingredients
            )
        ]

        missing = [
            ingredient for ingredient in recipe_ingredients
            if not any(
                pantry_item.lower() in ingredient
                or ingredient in pantry_item.lower()
                for pantry_item in pantry
            )
        ]

        recommendations.append({
            "recipeId": details["id"],
            "title": details["title"],
            "category": details["category"],
            "mealType": meal_type,
            "matchedIngredients": matched,
            "missingIngredients": missing,
            "instructions": details["instructions"],
            "thumbnail": details["thumbnail"],
            "recipeLink": details["recipe_link"],
            "matchCount": len(matched)
        })

    # Recipes using more pantry ingredients appear first.
    recommendations.sort(
        key=lambda recipe: recipe["matchCount"],
        reverse=True
    )

    return recommendations[:max_results]
