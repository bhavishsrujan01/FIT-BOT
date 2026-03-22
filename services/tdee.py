def calculate_tdee(age: int, weight_kg: float, height_cm: float, goal: str) -> int:
    # Mifflin-St Jeor BMR formula (male assumed for now)
    bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5

    # Moderate activity multiplier (1.55)
    tdee = bmr * 1.55

    # Adjust based on goal
    if goal == "lose":
        tdee -= 500   # calorie deficit
    elif goal == "gain":
        tdee += 300   # calorie surplus
    # maintain = no change

    return int(tdee)