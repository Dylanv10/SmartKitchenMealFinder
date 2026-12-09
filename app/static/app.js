
const API_BASE = "";
const USER_ID = 1;

// Get elements from the page
const ingredientForm = document.getElementById("ingredient-form");
const ingredientInput = document.getElementById("ingredient-input");
const pantryList = document.getElementById("pantry-list");
const ingredientCount = document.getElementById("ingredient-count");
const mealCount = document.getElementById("meal-count");
const profileName = document.getElementById("profile-name");
const recommendationArea = document.getElementById("recommendations");
const recommendationMessage = document.getElementById("recommendation-message");

// Safely display text returned by the API
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// Make API requests and handle errors
async function apiRequest(url, options = {}) {
    const response = await fetch(API_BASE + url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const message = data.detail || `Request failed (${response.status})`;
        throw new Error(message);
    }

    return data;
}

// Load the user's profile
async function loadProfile() {
    try {
        const user = await apiRequest(`/users/${USER_ID}`);
        profileName.textContent = user.name || "User";

        document.getElementById("dietary-input").value =
            user.dietary_preferences || "";

        document.getElementById("disliked-input").value =
            user.disliked_ingredients || "";

        document.getElementById("meals-input").value =
            user.preferred_meals || "";
    } catch (error) {
        profileName.textContent = "User " + USER_ID;
        console.error("Could not load profile:", error);
    }
}

// Load pantry ingredients from the database
async function loadPantry() {
    try {
        const data = await apiRequest(`/users/${USER_ID}/pantry`);
        const ingredients = data.ingredients || [];

        pantryList.innerHTML = "";

        if (ingredients.length === 0) {
            pantryList.innerHTML =
                '<p class="empty-message">Your pantry is empty. Add some ingredients!</p>';
        } else {
            ingredients.forEach(ingredient => {
                const tag = document.createElement("div");
                tag.className = "ingredient-tag";

                const name = document.createElement("span");
                name.textContent = ingredient;

                const removeButton = document.createElement("button");
                removeButton.className = "remove-ingredient";
                removeButton.type = "button";
                removeButton.textContent = "×";
                removeButton.title = "Remove " + ingredient;
                removeButton.addEventListener("click", () => {
                    removeIngredient(ingredient);
                });

                tag.append(name, removeButton);
                pantryList.appendChild(tag);
            });
        }

        ingredientCount.textContent = ingredients.length;
    } catch (error) {
        pantryList.innerHTML =
            '<p class="error-message">Could not load pantry: ' +
            escapeHTML(error.message) + '</p>';
    }
}

// Add a new ingredient
ingredientForm.addEventListener("submit", async event => {
    event.preventDefault();

    const ingredient = ingredientInput.value.trim();

    if (!ingredient) {
        return;
    }

    try {
        await apiRequest(`/users/${USER_ID}/pantry`, {
            method: "POST",
            body: JSON.stringify({ ingredient })
        });

        ingredientInput.value = "";
        await loadPantry();
        recommendationMessage.textContent =
            "Ingredient added to your pantry.";
    } catch (error) {
        recommendationMessage.textContent =
            "Could not add ingredient: " + error.message;
    }
});

// Remove an ingredient
async function removeIngredient(ingredient) {
    try {
        await apiRequest(
            `/users/${USER_ID}/pantry/${encodeURIComponent(ingredient)}`,
            { method: "DELETE" }
        );

        await loadPantry();
        recommendationMessage.textContent =
            "Ingredient removed from your pantry.";
    } catch (error) {
        recommendationMessage.textContent =
            "Could not remove ingredient: " + error.message;
    }
}

// Save dietary preferences
document.getElementById("save-preferences").addEventListener("click", async () => {
    const preferences = {
        dietary_preferences: document.getElementById("dietary-input").value.trim(),
        disliked_ingredients: document.getElementById("disliked-input").value.trim(),
        preferred_meals: document.getElementById("meals-input").value.trim()
    };

    try {
        await apiRequest(`/users/${USER_ID}/prefs`, {
            method: "PUT",
            body: JSON.stringify(preferences)
        });

        recommendationMessage.textContent =
            "Your food preferences were saved.";
    } catch (error) {
        recommendationMessage.textContent =
            "Could not save preferences: " + error.message;
    }
});

// Find meal recommendations
document.getElementById("find-meals").addEventListener("click", async () => {
    const mealType = document.getElementById("meal-type").value;
    const maxResults = Number(document.getElementById("max-results").value);

    recommendationArea.innerHTML =
        '<p class="empty-message">Finding recipes for you...</p>';

    recommendationMessage.textContent = "";

    try {
        const data = await apiRequest("/recommendations", {
            method: "POST",
            body: JSON.stringify({
                userId: USER_ID,
                mealType: mealType,
                maxResults: maxResults
            })
        });

        const recipes = data.recommendations || [];
        displayRecommendations(recipes);
    } catch (error) {
        recommendationArea.innerHTML =
            '<p class="error-message">Could not find meals: ' +
            escapeHTML(error.message) + '</p>';
    }
});

// Display recipe recommendations
function displayRecommendations(recipes) {
    recommendationArea.innerHTML = "";
    mealCount.textContent = recipes.length;

    if (recipes.length === 0) {
        recommendationArea.innerHTML = `
            <div class="empty-recipes">
                <span>🥗</span>
                <h3>No recommendations found</h3>
                <p>Try adding more ingredients to your pantry.</p>
            </div>
        `;
        return;
    }

    recipes.forEach(recipe => {
        const card = document.createElement("article");
        card.className = "recipe-card";

        const image = document.createElement("img");
        image.src = recipe.thumbnail || "";
        image.alt = recipe.title || "Recipe";
        image.loading = "lazy";
        image.onerror = () => {
            image.style.display = "none";
        };

        const content = document.createElement("div");
        content.className = "recipe-content";

        const title = document.createElement("h3");
        title.textContent = recipe.title || "Recipe";

        const matched = document.createElement("p");
        matched.innerHTML =
            "<strong>In your pantry:</strong> " +
            escapeHTML((recipe.matchedIngredients || []).join(", ") || "None listed");

        const missing = document.createElement("p");
        missing.innerHTML =
            "<strong>Still needed:</strong> " +
            escapeHTML((recipe.missingIngredients || []).join(", ") || "Nothing listed");

        const instructions = document.createElement("p");
        instructions.textContent = recipe.instructions
            ? recipe.instructions.slice(0, 220) +
              (recipe.instructions.length > 220 ? "..." : "")
            : "See the recipe link for instructions.";

        content.append(title, matched, missing, instructions);

        if (recipe.recipeLink) {
            const link = document.createElement("a");
            link.className = "recipe-link";
            link.href = recipe.recipeLink;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "View Full Recipe →";
            content.appendChild(link);
        }

        card.append(image, content);
        recommendationArea.appendChild(card);
    });
}

// Load existing information when the website opens
async function initializeWebsite() {
    await loadProfile();
    await loadPantry();
}

initializeWebsite();
