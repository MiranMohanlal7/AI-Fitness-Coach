from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import math
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.neighbors import NearestNeighbors

app = FastAPI()

# CORS middleware zodat de iPhone app verbinding kan maken
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Input modellen
# -----------------------------
class BodyMeasurements(BaseModel):
    height: float
    neck: float
    abdomen: float

class GoalSettings(BaseModel):
    height: float
    neck: float
    abdomen: float
    weight: float
    age: int
    activity_level: int
    goal_body_fat: float
    months: int

# -----------------------------
# Helper functies
# -----------------------------
def calculate_body_fat(height, neck, abdomen):
    body_fat = 495 / (1.0324 - 0.19077 * math.log10(abdomen - neck) + 0.15456 * math.log10(height)) - 450
    return round(body_fat, 1)

def calculate_macros(weight, height, age, activity_level, body_fat, goal_body_fat, months):
    bmr = 10 * weight + 6.25 * height - 5 * age + 5
    activity_multipliers = {1: 1.2, 2: 1.375, 3: 1.55, 4: 1.725, 5: 1.9}
    tdee = bmr * activity_multipliers.get(activity_level, 1.55)
    fat_to_lose = (body_fat - goal_body_fat) / 100 * weight
    daily_deficit = (fat_to_lose * 7700) / (months * 30)
    daily_calories = round(tdee - daily_deficit)
    protein = round(weight * 2.2)
    fat = round(daily_calories * 0.25 / 9)
    carbs = round((daily_calories - protein * 4 - fat * 9) / 4)
    return daily_calories, protein, fat, carbs, round(tdee)

# -----------------------------
# Endpoint 1: Test
# -----------------------------
@app.get("/")
def root():
    return {"message": "AI Fitness Coach API is running"}

# -----------------------------
# Endpoint 2: Body fat
# -----------------------------
@app.post("/body-fat")
def get_body_fat(data: BodyMeasurements):
    body_fat = calculate_body_fat(data.height, data.neck, data.abdomen)

    if body_fat < 6:
        category = "Essential fat"
    elif body_fat < 14:
        category = "Athletic"
    elif body_fat < 18:
        category = "Fitness"
    elif body_fat < 25:
        category = "Average"
    else:
        category = "Obese"

    return {
        "body_fat_percentage": body_fat,
        "category": category
    }

# -----------------------------
# Endpoint 3: Goal setting
# -----------------------------
@app.post("/goal-setting")
def get_goal(data: GoalSettings):
    body_fat = calculate_body_fat(data.height, data.neck, data.abdomen)
    daily_calories, protein, fat, carbs, tdee = calculate_macros(
        data.weight, data.height, data.age,
        data.activity_level, body_fat,
        data.goal_body_fat, data.months
    )

    return {
        "current_body_fat": body_fat,
        "daily_calories": daily_calories,
        "protein_g": protein,
        "fat_g": fat,
        "carbs_g": carbs,
        "tdee": tdee
    }

# -----------------------------
# Endpoint 4: Meal plan
# -----------------------------
@app.post("/meal-plan")
def get_meal_plan(data: GoalSettings):
    body_fat = calculate_body_fat(data.height, data.neck, data.abdomen)
    daily_calories, protein, fat, carbs, tdee = calculate_macros(
        data.weight, data.height, data.age,
        data.activity_level, body_fat,
        data.goal_body_fat, data.months
    )

    ROOT = Path(__file__).resolve().parent.parent
    foods = pd.read_csv(ROOT / "data" / "miran_food_dataset.csv")
    for col in ["calories", "protein", "fat", "carbs"]:
        foods[col] = pd.to_numeric(foods[col], errors="coerce")
    foods = foods.dropna().reset_index(drop=True)

    features = foods[["calories", "protein", "fat", "carbs"]].values.copy()
    features[:, 1] = features[:, 1] * 2
    nn_model = NearestNeighbors(n_neighbors=5, metric="euclidean")
    nn_model.fit(features)

    meals = {
        "Breakfast": 0.25,
        "Lunch": 0.35,
        "Dinner": 0.30,
        "Snack": 0.10
    }

    meal_plan = []
    used_foods = []

    for meal_name, pct in meals.items():
        meal_cal = daily_calories * pct
        meal_prot = protein * pct
        target = np.array([[meal_cal * 0.6, meal_prot * 0.8 * 2, 0, 0]])
        distances, indices = nn_model.kneighbors(target)

        for idx in indices[0]:
            food = foods.iloc[idx]
            if food["name"] not in used_foods:
                used_foods.append(food["name"])
                grams = (meal_cal / food["calories"]) * 100
                meal_plan.append({
                    "meal": meal_name,
                    "food": food["name"],
                    "grams": round(grams),
                    "calories": round(food["calories"] * grams / 100),
                    "protein_g": round(food["protein"] * grams / 100, 1)
                })
                break

    return {
        "daily_targets": {
            "calories": daily_calories,
            "protein_g": protein,
            "fat_g": fat,
            "carbs_g": carbs
        },
        "meal_plan": meal_plan
    }