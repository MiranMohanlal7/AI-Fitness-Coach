import math

def calculate_body_fat(height_cm, neck_cm, abdomen_cm):
    """
    Calculate body fat percentage using the US Navy formula for men.
    """
    body_fat = 495 / (1.0324 - 0.19077 * math.log10(abdomen_cm - neck_cm) + 0.15456 * math.log10(height_cm)) - 450
    return round(body_fat, 2)


print("=== Body Fat Calculator ===")
height = float(input("Enter your height in cm: "))
neck = float(input("Enter your neck circumference in cm: "))
abdomen = float(input("Enter your abdomen circumference in cm: "))

result = calculate_body_fat(height, neck, abdomen)

print(f"\nHeight:  {height} cm")
print(f"Neck:    {neck} cm")
print(f"Abdomen: {abdomen} cm")
print(f"\nEstimated body fat: {result}%")

if result < 10:
    category = "top tier"
elif result < 20:
    category = "Athletic"
elif result < 25:
    category = "gym rat"
elif result < 30:
    category = "Average"
else:
    category = "Time to lock in"

print(f"Category: {category}")