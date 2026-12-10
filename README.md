# Smart Kitchen and Meal Finder

## Project Description
Smart Kitchen and Meal Finder is a web application that helps users find meal ideas based on ingredients they already have in their kitchen.

Users can create a profile, add ingredients to their pantry, set food preferences, and receive recipe recommendations. The application compares available pantry ingredients with recipe ingredients and identifies ingredients that may be missing.

## Technologies Used
- Python
- FastAPI
- SQLite
- HTML, CSS, and JavaScript
- TheMealDB Recipe API
- Pytest
- Git and GitHub

## Application Architecture
The application is organized into three main service modules:

1. Recipe Service: Retrieves recipe information from an external recipe API and organizes the recipe data.
2. User Pantry Service: Manages user profiles, pantry ingredients, and food preferences.
3. Meal Planner Service: Compares pantry ingredients with recipes and generates meal recommendations.

The application uses REST API endpoints to receive requests and return JSON responses. The service modules handle the application's business logic. SQLite is used to store user and pantry information.

## Installation

1. Clone the GitHub repository.
2. Open the project folder in a terminal.
3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the virtual environment:

   **Linux:**
   `source .venv/bin/activate`

   **Windows PowerShell:**
   `.\.venv\Scripts\Activate.ps1`

5. Install the dependencies:

   `pip install -r requirements.txt`

## Running the Application

From the main project folder, run:

`python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`

Open the application in a web browser:

http://127.0.0.1:8000

## API Documentation

FastAPI automatically provides interactive API documentation.

After starting the application, open:

http://127.0.0.1:8000/docs

The documentation allows users to view and test the available API endpoints.

## Database

The application uses SQLite to store user profiles, pantry ingredients, and preferences. The database is initialized when the application starts.

## External API

The application uses TheMealDB to retrieve real recipe information. The recipe service organizes the returned information into a consistent format for the meal planner.

## Automated Testing

The project uses Pytest and FastAPI's test client.

To run the automated tests, use:

`python -m pytest -v`

## Project Goal

The goal of this project is to demonstrate REST API development, JSON communication, external API integration, database storage, service organization, input validation, error handling, and automated testing.