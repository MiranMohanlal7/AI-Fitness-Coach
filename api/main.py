from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import math
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.neighbors import NearestNeighbors

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    seed: int = 0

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

@app.get("/")
def root():
    return {"message": "AI Fitness Coach API is running"}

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
    return {"body_fat_percentage": body_fat, "category": category}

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
    meals = {"Breakfast": 0.25, "Lunch": 0.35, "Dinner": 0.30, "Snack": 0.10}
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
                    "protein_g": round(food["protein"] * grams / 100, 1),
                    "fat_g": round(food["fat"] * grams / 100, 1),
                    "carbs_g": round(food["carbs"] * grams / 100, 1)
                })
                break
    return {
        "daily_targets": {"calories": daily_calories, "protein_g": protein, "fat_g": fat, "carbs_g": carbs},
        "meal_plan": meal_plan
    }

@app.post("/week-meal-plan")
def get_week_meal_plan(data: GoalSettings):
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
    nn_model = NearestNeighbors(n_neighbors=10, metric="euclidean")
    nn_model.fit(features)

    def find_food(target_cal, target_prot, exclude=[], offset=0):
        target = np.array([[target_cal, target_prot * 2, 0, 0]])
        distances, indices = nn_model.kneighbors(target)
        all_indices = list(indices[0])
        rng = np.random.default_rng(data.seed + offset)
        rng.shuffle(all_indices)
        for idx in all_indices:
            food = foods.iloc[idx]
            if food["name"] not in exclude:
                grams = (target_cal / food["calories"]) * 100
                return {
                    "food": food["name"],
                    "grams": round(grams),
                    "calories": round(food["calories"] * grams / 100),
                    "protein_g": round(food["protein"] * grams / 100, 1),
                    "fat_g": round(food["fat"] * grams / 100, 1),
                    "carbs_g": round(food["carbs"] * grams / 100, 1)
                }
        return None

    breakfast = find_food(daily_calories * 0.25, protein * 0.25, offset=0)
    lunch = find_food(daily_calories * 0.30, protein * 0.30,
        exclude=[breakfast["food"]] if breakfast else [], offset=1)
    snack = find_food(daily_calories * 0.10, protein * 0.10, exclude=[
        breakfast["food"] if breakfast else "",
        lunch["food"] if lunch else ""
    ], offset=2)

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    used_dinners = []
    if breakfast: used_dinners.append(breakfast["food"])
    if lunch: used_dinners.append(lunch["food"])
    if snack: used_dinners.append(snack["food"])

    week_plan = []
    for i, day in enumerate(days):
        dinner = find_food(daily_calories * 0.35, protein * 0.35,
            exclude=used_dinners, offset=i + 3 + data.seed * 10)
        if dinner: used_dinners.append(dinner["food"])
        week_plan.append({
            "day": day,
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "snack": snack
        })

    return {
        "daily_targets": {"calories": daily_calories, "protein_g": protein, "fat_g": fat, "carbs_g": carbs},
        "week_plan": week_plan
    }