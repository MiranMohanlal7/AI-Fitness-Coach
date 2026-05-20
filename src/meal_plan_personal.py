import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from pathlib import Path

# -----------------------------
# 1) Load personal food dataset
# -----------------------------
ROOT = Path(__file__).resolve().parent.parent
# Laad jouw eigen persoonlijke dataset in plaats van de grote FOOD-DATA bestanden
foods = pd.read_csv(ROOT / "data" / "miran_food_dataset.csv")

print(f"Personal foods loaded: {len(foods)}")
print(f"Categories: {foods['category'].unique()}")

# -----------------------------
# 2) Clean data
# -----------------------------
for col in ["calories", "protein", "fat", "carbs"]:
    foods[col] = pd.to_numeric(foods[col], errors="coerce")

foods = foods.dropna().reset_index(drop=True)
print(f"Foods after cleaning: {len(foods)}")

# -----------------------------
# 3) Build Nearest Neighbor model
# -----------------------------
# Eiwit krijgt hogere weging want dat is het belangrijkste macro voor fitness
features = foods[["calories", "protein", "fat", "carbs"]].values.copy()
features[:, 1] = features[:, 1] * 2  # protein weging x2

nn_model = NearestNeighbors(n_neighbors=5, metric="euclidean")
nn_model.fit(features)

print("Nearest Neighbor model trained on personal dataset")

# -----------------------------
# 4) Find best matching food
# -----------------------------
def find_best_food(target_calories, target_protein, target_fat, target_carbs, exclude=[], preferred_category=None):
    target = np.array([[target_calories, target_protein * 2, target_fat, target_carbs]])
    distances, indices = nn_model.kneighbors(target)

    # Eerst proberen een voedingsmiddel te vinden uit de gewenste categorie
    if preferred_category:
        for idx in indices[0]:
            food = foods.iloc[idx]
            if food["name"] not in exclude and food["category"] == preferred_category:
                return food

    # Anders gewoon de dichtstbijzijnde
    for idx in indices[0]:
        food_name = foods.iloc[idx]["name"]
        if food_name not in exclude:
            return foods.iloc[idx]

    return foods.iloc[indices[0][0]]

# -----------------------------
# 5) Generate meal plan
# -----------------------------
def generate_meal_plan(daily_calories, daily_protein, daily_fat, daily_carbs):

    print("\n" + "="*55)
    print("   AI FITNESS COACH — PERSONAL DAILY MEAL PLAN")
    print("="*55)
    print(f"  Daily targets:")
    print(f"    Calories: {daily_calories} kcal")
    print(f"    Protein:  {daily_protein}g")
    print(f"    Fat:      {daily_fat}g")
    print(f"    Carbs:    {daily_carbs}g")
    print("="*55)

    used_foods = []
    total_cal = 0
    total_prot = 0
    total_fat_actual = 0
    total_carbs_actual = 0

    # Maaltijdverdeling en gewenste categorieën per maaltijd
    meals = {
        "Breakfast": {
            "split": (0.25, 0.25, 0.25, 0.25),
            "protein_cat": "breakfast",
            "carb_cat": "carbs"
        },
        "Lunch": {
            "split": (0.35, 0.35, 0.35, 0.35),
            "protein_cat": "protein",
            "carb_cat": "carbs"
        },
        "Dinner": {
            "split": (0.30, 0.30, 0.30, 0.30),
            "protein_cat": "protein",
            "carb_cat": "carbs"
        },
        "Snack": {
            "split": (0.10, 0.10, 0.10, 0.10),
            "protein_cat": "snack",
            "carb_cat": "fruit"
        }
    }

    for meal_name, meal_info in meals.items():
        cal_pct, prot_pct, fat_pct, carb_pct = meal_info["split"]

        meal_cal = daily_calories * cal_pct
        meal_prot = daily_protein * prot_pct
        meal_fat = daily_fat * fat_pct
        meal_carbs = daily_carbs * carb_pct

        # Eiwitbron voor 60% van de maaltijdcalorieën
        protein_food = find_best_food(
            meal_cal * 0.6,
            meal_prot * 0.8,
            meal_fat * 0.3,
            meal_carbs * 0.2,
            exclude=used_foods,
            preferred_category=meal_info["protein_cat"]
        )
        used_foods.append(protein_food["name"])

        # Koolhydraatbron voor 40% van de maaltijdcalorieën
        carb_food = find_best_food(
            meal_cal * 0.4,
            meal_prot * 0.2,
            meal_fat * 0.2,
            meal_carbs * 0.8,
            exclude=used_foods,
            preferred_category=meal_info["carb_cat"]
        )
        used_foods.append(carb_food["name"])

        # Bereken gram op basis van caloriedoel
        grams1 = ((meal_cal * 0.6) / protein_food["calories"]) * 100 if protein_food["calories"] > 0 else 100
        grams2 = ((meal_cal * 0.4) / carb_food["calories"]) * 100 if carb_food["calories"] > 0 else 100

        # Bereken werkelijke macros
        cal1 = (protein_food["calories"] * grams1) / 100
        prot1 = (protein_food["protein"] * grams1) / 100
        fat1 = (protein_food["fat"] * grams1) / 100
        carbs1 = (protein_food["carbs"] * grams1) / 100

        cal2 = (carb_food["calories"] * grams2) / 100
        prot2 = (carb_food["protein"] * grams2) / 100
        fat2 = (carb_food["fat"] * grams2) / 100
        carbs2 = (carb_food["carbs"] * grams2) / 100

        meal_total_cal = cal1 + cal2
        meal_total_prot = prot1 + prot2
        meal_total_fat = fat1 + fat2
        meal_total_carbs = carbs1 + carbs2

        total_cal += meal_total_cal
        total_prot += meal_total_prot
        total_fat_actual += meal_total_fat
        total_carbs_actual += meal_total_carbs

        print(f"\n  {meal_name}:")
        print(f"    Protein source: {protein_food['name']} ({round(grams1, 0)}g)")
        print(f"    Carb source:    {carb_food['name']} ({round(grams2, 0)}g)")
        print(f"    Calories: {round(meal_total_cal, 0)} kcal")
        print(f"    Protein:  {round(meal_total_prot, 1)}g")
        print(f"    Fat:      {round(meal_total_fat, 1)}g")
        print(f"    Carbs:    {round(meal_total_carbs, 1)}g")

    print("\n" + "-"*55)
    print(f"  DAILY TOTALS vs TARGETS:")
    print(f"    Calories: {round(total_cal, 0)} kcal (target: {daily_calories})")
    print(f"    Protein:  {round(total_prot, 1)}g (target: {daily_protein}g)")
    print(f"    Fat:      {round(total_fat_actual, 1)}g (target: {daily_fat}g)")
    print(f"    Carbs:    {round(total_carbs_actual, 1)}g (target: {daily_carbs}g)")

    if total_fat_actual > daily_fat * 1.2:
        print(f"\n  WARNING: Fat is too high.")
    elif total_carbs_actual < daily_carbs * 0.8:
        print(f"\n  WARNING: Carbs are too low.")
    else:
        print(f"\n  Good plan!")

    print("="*55)

# -----------------------------
# 6) Test
# -----------------------------
generate_meal_plan(
    daily_calories=2500,
    daily_protein=180,
    daily_fat=70,
    daily_carbs=280
)
# -----------------------------
# 7) Calculate macro accuracy
# -----------------------------
def calculate_accuracy(daily_calories, daily_protein, daily_fat, daily_carbs):
    
    # Run meal plan and capture totals
    used_foods = []
    total_cal = 0
    total_prot = 0
    total_fat_actual = 0
    total_carbs_actual = 0

    meals = {
        "Breakfast": (0.25, 0.25, 0.25, 0.25),
        "Lunch":     (0.35, 0.35, 0.35, 0.35),
        "Dinner":    (0.30, 0.30, 0.30, 0.30),
        "Snack":     (0.10, 0.10, 0.10, 0.10)
    }

    for meal_name, (cal_pct, prot_pct, fat_pct, carb_pct) in meals.items():
        meal_cal = daily_calories * cal_pct
        meal_prot = daily_protein * prot_pct
        meal_fat = daily_fat * fat_pct
        meal_carbs = daily_carbs * carb_pct

        protein_food = find_best_food(meal_cal * 0.6, meal_prot * 0.8, meal_fat * 0.3, meal_carbs * 0.2, exclude=used_foods)
        used_foods.append(protein_food["name"])
        carb_food = find_best_food(meal_cal * 0.4, meal_prot * 0.2, meal_fat * 0.2, meal_carbs * 0.8, exclude=used_foods)
        used_foods.append(carb_food["name"])

        grams1 = ((meal_cal * 0.6) / protein_food["calories"]) * 100 if protein_food["calories"] > 0 else 100
        grams2 = ((meal_cal * 0.4) / carb_food["calories"]) * 100 if carb_food["calories"] > 0 else 100

        total_cal += (protein_food["calories"] * grams1 / 100) + (carb_food["calories"] * grams2 / 100)
        total_prot += (protein_food["protein"] * grams1 / 100) + (carb_food["protein"] * grams2 / 100)
        total_fat_actual += (protein_food["fat"] * grams1 / 100) + (carb_food["fat"] * grams2 / 100)
        total_carbs_actual += (protein_food["carbs"] * grams1 / 100) + (carb_food["carbs"] * grams2 / 100)

    # Calculate percentage deviation from target
    cal_dev = abs(total_cal - daily_calories) / daily_calories * 100
    prot_dev = abs(total_prot - daily_protein) / daily_protein * 100
    fat_dev = abs(total_fat_actual - daily_fat) / daily_fat * 100
    carbs_dev = abs(total_carbs_actual - daily_carbs) / daily_carbs * 100

    print("\n" + "="*55)
    print("   MACRO ACCURACY REPORT")
    print("="*55)
    print(f"  Calories:     {round(total_cal, 0)} kcal | deviation: {round(cal_dev, 1)}%")
    print(f"  Protein:      {round(total_prot, 1)}g    | deviation: {round(prot_dev, 1)}%")
    print(f"  Fat:          {round(total_fat_actual, 1)}g    | deviation: {round(fat_dev, 1)}%")
    print(f"  Carbs:        {round(total_carbs_actual, 1)}g   | deviation: {round(carbs_dev, 1)}%")
    print(f"\n  Average deviation: {round((cal_dev + prot_dev + fat_dev + carbs_dev) / 4, 1)}%")
    print("="*55)

calculate_accuracy(
    daily_calories=2500,
    daily_protein=180,
    daily_fat=70,
    daily_carbs=280
)