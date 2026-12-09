
from app.database import get_connection


def create_user(name):
    if not name or not name.strip():
        raise ValueError("User name is required.")

    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO users (name) VALUES (?)",
            (name.strip(),)
        )
        connection.commit()
        return cursor.lastrowid


def get_user(user_id):
    with get_connection() as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        return dict(user) if user else None


def update_user(user_id, name=None):
    if name is not None and not name.strip():
        raise ValueError("User name cannot be empty.")

    with get_connection() as connection:
        if name is not None:
            connection.execute(
                "UPDATE users SET name = ? WHERE id = ?",
                (name.strip(), user_id)
            )
        connection.commit()
        return connection.total_changes > 0


def delete_user(user_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM pantry WHERE user_id = ?",
            (user_id,)
        )
        cursor = connection.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,)
        )
        connection.commit()
        return cursor.rowcount > 0


def get_pantry(user_id):
    with get_connection() as connection:
        ingredients = connection.execute(
            "SELECT ingredient FROM pantry WHERE user_id = ?",
            (user_id,)
        ).fetchall()

        return [row["ingredient"] for row in ingredients]


def add_ingredient(user_id, ingredient):
    if not ingredient or not ingredient.strip():
        raise ValueError("Ingredient name is required.")

    with get_connection() as connection:
        user = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not user:
            raise ValueError("User not found.")

        connection.execute(
            "INSERT OR IGNORE INTO pantry (user_id, ingredient) VALUES (?, ?)",
            (user_id, ingredient.strip().lower())
        )
        connection.commit()

    return get_pantry(user_id)


def remove_ingredient(user_id, ingredient):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM pantry WHERE user_id = ? AND ingredient = ?",
            (user_id, ingredient.strip().lower())
        )
        connection.commit()
        return cursor.rowcount > 0


def update_preferences(user_id, dietary_preferences="",
                       disliked_ingredients="", preferred_meals=""):
    with get_connection() as connection:
        cursor = connection.execute(
            """UPDATE users
               SET dietary_preferences = ?,
                   disliked_ingredients = ?,
                   preferred_meals = ?
               WHERE id = ?""",
            (
                dietary_preferences,
                disliked_ingredients,
                preferred_meals,
                user_id
            )
        )
        connection.commit()
        return cursor.rowcount > 0
