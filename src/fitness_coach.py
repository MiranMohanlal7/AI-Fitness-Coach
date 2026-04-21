import math

# -----------------------------
# US Navy Formula
# -----------------------------
def calculate_body_fat(height_cm, neck_cm, abdomen_cm):
    """
    Calculate body fat percentage using the US Navy formula for men.
    """
    body_fat = 495 / (1.0324 - 0.19077 * math.log10(abdomen_cm - neck_cm) + 0.15456 * math.log10(height_cm)) - 450
    return round(body_fat, 2)

# -----------------------------
# BMR and TDEE
# -----------------------------
def calculate_bmr(weight_kg, height_cm, age, gender="male"):
    """
    Calculate Basal Metabolic Rate using Mifflin St Jeor formula.
    """
    if gender == "male":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    return round(bmr, 0)

def calculate_tdee(bmr, activity_level):
    """
    Calculate Total Daily Energy Expenditure.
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

# -----------------------------
# Realistic check
# -----------------------------
def check_realistic_goal(current_bf, goal_bf, months):
    """
    Check if the goal is realistic.
    Maximum safe fat loss is 1% body fat per month.
    """
    bf_to_lose = current_bf - goal_bf
    bf_per_month = bf_to_lose / months

    if goal_bf >= current_bf:
        return False, f"Your goal body fat is higher than or equal to your current body fat. Please enter a lower goal."

    if bf_per_month > 1.5:
        recommended_months = math.ceil(bf_to_lose / 1.0)
        return False, f"This goal is not realistic. You want to lose {bf_to_lose}% body fat in {months} months. That is {round(bf_per_month, 1)}% per month which is too aggressive. The maximum safe rate is 1% per month. You need at least {recommended_months} months to reach this goal safely."

    if bf_per_month > 1.0:
        return True, f"This goal is ambitious. You want to lose {round(bf_per_month, 1)}% body fat per month. This is possible but will require strict dieting and training."

    return True, f"This goal is realistic and safe. You will lose approximately {round(bf_per_month, 1)}% body fat per month."

# -----------------------------
# Goal Setting
# -----------------------------
def calculate_goal_setting(weight_kg, height_cm, age, current_body_fat, goal_body_fat, months_to_goal, activity_level, gender="male"):
    """
    Calculate personalised nutrition plan based on goal body fat percentage.
    """

    # Step 1: Get goal message
    is_realistic, message = check_realistic_goal(current_body_fat, goal_body_fat, months_to_goal)

    # Step 2: Calculate fat mass and lean mass
    current_fat_kg = weight_kg * (current_body_fat / 100)
    current_lean_kg = weight_kg - current_fat_kg
    goal_weight_kg = current_lean_kg / (1 - goal_body_fat / 100)
    fat_to_lose_kg = weight_kg - goal_weight_kg

    # Step 3: Calculate required calorie deficit
    total_calories_to_burn = fat_to_lose_kg * 7700
    days_to_goal = months_to_goal * 30
    daily_deficit = total_calories_to_burn / days_to_goal

    # Step 4: Calculate BMR and TDEE
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    tdee = calculate_tdee(bmr, activity_level)

    # Step 5: Calculate daily calorie target
    daily_calories = tdee - daily_deficit

    # Step 6: Calculate macro targets
    protein_g = round(current_lean_kg * 2.2, 0)
    fat_g = round((daily_calories * 0.25) / 9, 0)
    carbs_g = round((daily_calories - (protein_g * 4) - (fat_g * 9)) / 4, 0)

    # Step 7: Safety check
    if daily_calories < 1500:
        warning = "WARNING: Calorie target is very low. Consider extending your deadline."
    elif daily_deficit > 700:
        warning = "WARNING: Deficit is too aggressive. Risk of muscle loss. Consider extending your deadline."
    else:
        warning = "Your plan looks safe and sustainable."

    # Step 8: Print results
    print("\n" + "="*50)
    print("       AI FITNESS COACH — GOAL SETTING")
    print("="*50)
    print(f"  Goal check: {message}")
    print("-"*50)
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
# Main: User input
# -----------------------------
print("="*50)
print("       AI FITNESS COACH")
print("="*50)

print("\n--- Step 1: Body measurements ---")
height = float(input("Height (cm): "))
neck = float(input("Neck circumference (cm): "))
abdomen = float(input("Abdomen circumference (cm): "))
weight = float(input("Current weight (kg): "))

# Calculate body fat automatically
current_bf = calculate_body_fat(height, neck, abdomen)

print(f"\nCalculated body fat: {current_bf}%")

if current_bf < 10:
    category = "Essential fat"
elif current_bf < 20:
    category = "Athletic"
elif current_bf < 25:
    category = "Fitness"
elif current_bf < 30:
    category = "Average"
else:
    category = "Obese"

print(f"Category: {category}")

print("\n--- Step 2: Personal details ---")
age = int(input("Age: "))

print("\nActivity level:")
print("1 = Sedentary (little or no exercise)")
print("2 = Lightly active (1-2 days per week)")
print("3 = Moderately active (3-4 days per week)")
print("4 = Very active (5 days per week)")
print("5 = Extremely active (6-7 days per week)")
activity = int(input("\nYour activity level (1-5): "))

print("\n--- Step 3: Your goal ---")
goal_bf = float(input("Goal body fat %: "))

while True:
    months = int(input("Months to reach goal: "))
    is_realistic, message = check_realistic_goal(current_bf, goal_bf, months)

    if not is_realistic:
        bf_to_lose = current_bf - goal_bf
        min_months = math.ceil(bf_to_lose / 1.0)
        print(f"\n  WARNING: {message}")
        print(f"  Minimum months required: {min_months}")
        print(f"  Please enter at least {min_months} months.\n")
    else:
        break

calculate_goal_setting(
    weight_kg=weight,
    height_cm=height,
    age=age,
    current_body_fat=current_bf,
    goal_body_fat=goal_bf,
    months_to_goal=months,
    activity_level=activity
)