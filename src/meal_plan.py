import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from pathlib import Path

# -----------------------------
# 1) Load all food datasets
# -----------------------------
# Path zoekt de hoofdmap van het project op basis van waar dit bestand staat
ROOT = Path(__file__).resolve().parent.parent
data_dir = ROOT / "data"

# Laad alle 5 CSV bestanden en voeg ze samen in één grote lijst
dfs = []
for i in range(1, 6):
    path = data_dir / f"FOOD-DATA-GROUP{i}.csv"
    df = pd.read_csv(path, encoding="latin-1")
    dfs.append(df)

# Plak alle 5 dataframes onder elkaar tot één grote dataset
foods = pd.concat(dfs, ignore_index=True)

print(f"Total foods loaded: {len(foods)}")

# -----------------------------
# 2) Clean and prepare data
# -----------------------------
# Hernoem de kolommen naar kortere namen
foods = foods.rename(columns={
    "food": "name",
    "Caloric Value": "calories",
    "Protein": "protein",
    "Fat": "fat",
    "Carbohydrates": "carbs"
})

# Houd alleen de kolommen bij die we nodig hebben
foods = foods[["name", "calories", "protein", "fat", "carbs"]].copy()

# Zet alle waarden om naar getallen
for col in ["calories", "protein", "fat", "carbs"]:
    foods[col] = pd.to_numeric(foods[col], errors="coerce")

# Verwijder alle rijen waar een waarde ontbreekt
foods = foods.dropna().reset_index(drop=True)

# -----------------------------
# 3) Filter out fast food and restaurant food
# -----------------------------
fast_food_keywords = [
    "mcdonalds", "mcdonald", "taco bell", "burger king", "subway",
    "kfc", "wendy", "pizza hut", "dominos", "starbucks", "chipotle",
    "restaurant", "fast food", "crispy chicken", "premium", "whopper", "big mac"
]

def is_fast_food(name):
    name_lower = str(name).lower()
    return any(keyword in name_lower for keyword in fast_food_keywords)

foods = foods[~foods["name"].apply(is_fast_food)].reset_index(drop=True)

print(f"Foods after removing fast food: {len(foods)}")

# -----------------------------
# 4) Build Nearest Neighbor model
# -----------------------------
# Eiwit krijgt een hogere weging omdat het het belangrijkste macro is voor fitness
features = foods[["calories", "protein", "fat", "carbs"]].values.copy()
features[:, 1] = features[:, 1] * 2  # protein weging x2

nn_model = NearestNeighbors(n_neighbors=10, metric="euclidean")
nn_model.fit(features)

print("Nearest Neighbor model trained with protein weighting")

# -----------------------------
# 5) Find best matching food
# -----------------------------
def find_best_food(target_calories, target_protein, target_fat, target_carbs, exclude=[]):
    # Pas dezelfde protein weging toe op het target
    target = np.array([[target_calories, target_protein * 2, target_fat, target_carbs]])
    distances, indices = nn_model.kneighbors(target)
    
    # Loop door de resultaten en sla voedingsmiddelen over die al zijn gebruikt
    for idx in indices[0]:
        food_name = foods.iloc[idx]["name"]
        if food_name not in exclude:
            return foods.iloc[idx]
    
    return foods.iloc[indices[0][0]]

# -----------------------------
# 6) Generate meal plan
# -----------------------------
def generate_meal_plan(daily_calories, daily_protein, daily_fat, daily_carbs):
    
    # Verdeel de dagelijkse macros over vier maaltijden
    meals = {
        "Breakfast": (0.25, 0.25, 0.25, 0.25),
        "Lunch":     (0.35, 0.35, 0.35, 0.35),
        "Dinner":    (0.30, 0.30, 0.30, 0.30),
        "Snack":     (0.10, 0.10, 0.10, 0.10)
    }
    
    print("\n" + "="*55)
    print("       AI FITNESS COACH — DAILY MEAL PLAN")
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
    
    for meal_name, (cal_pct, prot_pct, fat_pct, carb_pct) in meals.items():
        
        meal_cal = daily_calories * cal_pct
        meal_prot = daily_protein * prot_pct
        meal_fat = daily_fat * fat_pct
        meal_carbs = daily_carbs * carb_pct
        
        # Voedingsmiddel 1: hoog in eiwit laag in vet voor 60% van de maaltijdcalorieën
        protein_food = find_best_food(
            meal_cal * 0.6,
            meal_prot * 0.8,
            meal_fat * 0.3,
            meal_carbs * 0.2,
            exclude=used_foods
        )
        used_foods.append(protein_food["name"])
        
        # Voedingsmiddel 2: hoog in koolhydraten laag in vet voor 40% van de maaltijdcalorieën
        carb_food = find_best_food(
            meal_cal * 0.4,
            meal_prot * 0.2,
            meal_fat * 0.2,
            meal_carbs * 0.8,
            exclude=used_foods
        )
        used_foods.append(carb_food["name"])
        
        # Bereken gram voor protein food
        if protein_food["calories"] > 0:
            grams1 = ((meal_cal * 0.6) / protein_food["calories"]) * 100
        else:
            grams1 = 100
            
        # Bereken gram voor carb food
        if carb_food["calories"] > 0:
            grams2 = ((meal_cal * 0.4) / carb_food["calories"]) * 100
        else:
            grams2 = 100
        
        # Bereken werkelijke macros voor beide voedingsmiddelen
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
    
    # Vergelijk totalen met doelen
    print("\n" + "-"*55)
    print(f"  DAILY TOTALS vs TARGETS:")
    print(f"    Calories: {round(total_cal, 0)} kcal (target: {daily_calories})")
    print(f"    Protein:  {round(total_prot, 1)}g (target: {daily_protein}g)")
    print(f"    Fat:      {round(total_fat_actual, 1)}g (target: {daily_fat}g)")
    print(f"    Carbs:    {round(total_carbs_actual, 1)}g (target: {daily_carbs}g)")
    
    # Geef feedback op de totalen
    if total_fat_actual > daily_fat * 1.2:
        print(f"\n  WARNING: Fat is too high.")
    elif total_carbs_actual < daily_carbs * 0.8:
        print(f"\n  WARNING: Carbs are too low.")
    else:
        print(f"\n  Good plan!")
    
    print("="*55)

# -----------------------------
# 7) Test with example values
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