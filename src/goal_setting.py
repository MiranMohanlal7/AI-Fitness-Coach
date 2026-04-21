# -----------------------------
# Goal Setting Feature
# AI Fitness Coach
# -----------------------------

def calculate_bmr(weight_kg, height_cm, age, gender="male"):
    """
    Calculate Basal Metabolic Rate using Mifflin St Jeor formula.
    BMR = how many calories your body burns at complete rest.
    """
    if gender == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    return round(bmr, 0)

def calculate_tdee(bmr, activity_level):
    """
    Calculate Total Daily Energy Expenditure.
    TDEE = how many calories you burn per day based on activity level.
    
    Activity levels:
    1 = sedentary (little or no exercise)
    2 = lightly active (1-2 days per week)
    3 = moderately active (3-4 days per week)
    4 = very active (5 days per week)
    5 = extremely active (6-7 days per week)
    """
    activity_multipliers = {
        1: 1.2,
        2: 1.375,
        3: 1.55,
        4: 1.725,
        5: 1.9
    }
    tdee = bmr * activity_multipliers.get(activity_level, 1.55)
    return round(tdee, 0)

def calculate_goal_setting(
    weight_kg,
    height_cm,
    age,
    current_body_fat,
    goal_body_fat,
    months_to_goal,
    activity_level,
    gender="male"
):
    """
    Calculate personalised nutrition plan based on goal body fat percentage.
    """

    # -----------------------------
    # Step 1: Calculate current fat mass and lean mass
    # -----------------------------
    current_fat_kg = weight_kg * (current_body_fat / 100)
    current_lean_kg = weight_kg - current_fat_kg

    # -----------------------------
    # Step 2: Calculate goal weight
    # -----------------------------
    # At goal body fat percentage lean mass stays the same
    goal_weight_kg = current_lean_kg / (1 - goal_body_fat / 100)
    fat_to_lose_kg = weight_kg - goal_weight_kg

    # -----------------------------
    # Step 3: Calculate required calorie deficit
    # -----------------------------
    # 1 kg of fat = 7700 calories
    total_calories_to_burn = fat_to_lose_kg * 7700
    days_to_goal = months_to_goal * 30
    daily_deficit = total_calories_to_burn / days_to_goal

    # -----------------------------
    # Step 4: Calculate BMR and TDEE
    # -----------------------------
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    tdee = calculate_tdee(bmr, activity_level)

    # -----------------------------
    # Step 5: Calculate daily calorie target
    # -----------------------------
    daily_calories = tdee - daily_deficit

    # -----------------------------
    # Step 6: Calculate macro targets
    # Protein: 2.2g per kg of lean mass
    # Fat: 25% of total calories
    # Carbs: rest of calories
    # -----------------------------
    protein_g = round(current_lean_kg * 2.2, 0)
    fat_g = round((daily_calories * 0.25) / 9, 0)
    carbs_g = round((daily_calories - (protein_g * 4) - (fat_g * 9)) / 4, 0)

    # -----------------------------
    # Step 7: Safety check
    # -----------------------------
    if daily_calories < 1500:
        warning = "WARNING: Calorie target is very low. Consider extending your deadline."
    elif daily_deficit > 700:
        warning = "WARNING: Deficit is too aggressive. Risk of muscle loss. Consider extending your deadline."
    else:
        warning = "Your plan looks safe and sustainable."

    # -----------------------------
    # Step 8: Print results
    # -----------------------------
    print("\n" + "="*50)
    print("       AI FITNESS COACH — GOAL SETTING")
    print("="*50)
    print(f"  Current weight:      {weight_kg} kg")
    print(f"  Current body fat:    {current_body_fat}%")
    print(f"  Goal body fat:       {goal_body_fat}%")
    print(f"  Deadline:            {months_to_goal} months")
    print("-"*50)
    print(f"  Current fat mass:    {round(current_fat_kg, 1)} kg")
    print(f"  Current lean mass:   {round(current_lean_kg, 1)} kg")
    print(f"  Goal weight:         {round(goal_weight_kg, 1)} kg")
    print(f"  Fat to lose:         {round(fat_to_lose_kg, 1)} kg")
    print("-"*50)
    print(f"  BMR:                 {bmr} kcal/day")
    print(f"  TDEE:                {tdee} kcal/day")
    print(f"  Daily deficit:       {round(daily_deficit, 0)} kcal")
    print("-"*50)
    print(f"  Daily calories:      {round(daily_calories, 0)} kcal")
    print(f"  Daily protein:       {protein_g}g")
    print(f"  Daily fats:          {fat_g}g")
    print(f"  Daily carbs:         {carbs_g}g")
    print("-"*50)
    print(f"  {warning}")
    print("="*50)

# -----------------------------
# Test with your own measurements
# -----------------------------
print("=== AI FITNESS COACH — GOAL SETTING ===")
print("Please enter your details:\n")

weight = float(input("Current weight (kg): "))
height = float(input("Height (cm): "))
age = int(input("Age: "))
current_bf = float(input("Current body fat % (from US Navy formula): "))
goal_bf = float(input("Goal body fat %: "))
months = int(input("Months to reach goal: "))

print("\nActivity level:")
print("1 = Sedentary (little or no exercise)")
print("2 = Lightly active (1-2 days per week)")
print("3 = Moderately active (3-4 days per week)")
print("4 = Very active (5 days per week)")
print("5 = Extremely active (6-7 days per week)")
activity = int(input("\nYour activity level (1-5): "))

calculate_goal_setting(
    weight_kg=weight,
    height_cm=height,
    age=age,
    current_body_fat=current_bf,
    goal_body_fat=goal_bf,
    months_to_goal=months,
    activity_level=activity
)