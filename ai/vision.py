import json
from ai.groq_client import vision_completion
from ai.prompts import VISION_PROMPT


def analyze_meal_image(image_url: str) -> dict:
    """Analyze a meal photo and return estimated calories/macros as a dict.

    Returns:
        dict with keys: meal_name, calories, protein_g, carbs_g, fat_g
        Or None if analysis fails.
    """
    try:
        raw = vision_completion(image_url, VISION_PROMPT)

        # Clean up response — strip markdown fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]  # remove first line
            cleaned = cleaned.rsplit("```", 1)[0]  # remove last fence
        cleaned = cleaned.strip()

        data = json.loads(cleaned)

        # Validate required fields
        required = ["meal_name", "calories", "protein_g", "carbs_g", "fat_g"]
        for key in required:
            if key not in data:
                return None

        return {
            "meal_name": str(data["meal_name"]),
            "calories": int(data["calories"]),
            "protein_g": float(data["protein_g"]),
            "carbs_g": float(data["carbs_g"]),
            "fat_g": float(data["fat_g"]),
        }

    except (json.JSONDecodeError, KeyError, ValueError, Exception):
        return None
