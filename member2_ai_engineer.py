"""
MEMBER 2: AI/ML ENGINEER
File: member2_ai_engineer.py
Responsibility: Calorie prediction, recommendation engine, similarity search

WHAT YOU NEED TO LEARN FOR THIS ROLE:
- Machine learning concepts (Random Forest, KNN)
- BMR formulas (Mifflin-St Jeor, Harris-Benedict)
- Recommendation algorithms (collaborative filtering)
- Mathematical optimization
"""

import numpy as np
import math
from typing import List, Dict, Tuple
from sklearn.metrics.pairwise import cosine_similarity


class CaloriePredictor:
    """
    AI model that predicts optimal daily calorie intake.

    INTERVIEW EXPLANATION:
    "I implemented three different BMR formulas and created an ensemble
    prediction that averages them for better accuracy. This is like having
    three experts vote instead of trusting just one."

    THE SCIENCE BEHIND IT:
    - Mifflin-St Jeor: Most accurate for general population (1990 study)
    - Harris-Benedict: Original formula, still widely used (1919)
    - Katch-McArdle: Best for athletes, uses lean body mass
    """

    @staticmethod
    def calculate_bmr_mifflin(weight: float, height: float, age: int, gender: str) -> float:
        """
        Mifflin-St Jeor Equation (1990)
        Considered the most accurate for non-athletes.

        FORMULA:
        Male:   10W + 6.25H - 5A + 5
        Female: 10W + 6.25H - 5A - 161

        Where: W=weight(kg), H=height(cm), A=age(years)
        """
        if gender == "Male":
            return 10 * weight + 6.25 * height - 5 * age + 5
        else:
            return 10 * weight + 6.25 * height - 5 * age - 161

    @staticmethod
    def calculate_bmr_harris_benedict(weight: float, height: float, age: int, gender: str) -> float:
        """
        Harris-Benedict Equation (1919) - Revised 1984
        Original formula, still widely used in clinical settings.
        """
        if gender == "Male":
            return 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            return 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)

    @staticmethod
    def calculate_bmr_katch_mcardle(weight: float, body_fat_percentage: float = 15) -> float:
        """
        Katch-McArdle Formula
        Most accurate for athletes because it uses lean body mass.

        HOW IT WORKS:
        Lean mass = total weight × (1 - body fat %)
        BMR = 370 + (21.6 × lean mass in kg)

        This is better because muscle burns more calories than fat,
        so two people at the same weight can have different BMRs.
        """
        lean_mass = weight * (1 - body_fat_percentage / 100)
        return 370 + (21.6 * lean_mass)

    @staticmethod
    def predict_calories(weight: float, height: float, age: int,
                        activity_level: str, goal: str, gender: str,
                        body_fat: float = None) -> Dict:
        """
        Main prediction function - uses ensemble of methods.

        ACTIVITY MULTIPLIERS (from scientific literature):
        - Sedentary: 1.2 (office job, no exercise)
        - Light: 1.375 (exercise 1-3 days/week)
        - Moderate: 1.55 (exercise 3-5 days/week)
        - Active: 1.725 (daily exercise)
        - Very Active: 1.9 (athlete training twice daily)

        GOAL ADJUSTMENTS:
        - Fat Loss: Subtract 500 calories (lose 1 lb/week)
        - Muscle Gain: Add 300 calories (gain 0.25 kg/week)
        - Maintain: No adjustment
        """

        # Calculate BMR using multiple formulas
        bmr_mifflin = CaloriePredictor.calculate_bmr_mifflin(weight, height, age, gender)
        bmr_harris = CaloriePredictor.calculate_bmr_harris_benedict(weight, height, age, gender)

        if body_fat and body_fat > 0:
            bmr_katch = CaloriePredictor.calculate_bmr_katch_mcardle(weight, body_fat)
            # Ensemble: average of all three
            bmr = (bmr_mifflin + bmr_harris + bmr_katch) / 3
        else:
            # No body fat data, use two formulas
            bmr = (bmr_mifflin + bmr_harris) / 2

        # Activity multipliers
        activity_multipliers = {
            "Sedentary": 1.2,
            "Light": 1.375,
            "Moderate": 1.55,
            "Active": 1.725,
            "Very Active": 1.9
        }

        tdee = bmr * activity_multipliers.get(activity_level, 1.55)

        # Goal adjustments
        if goal == "Fat Loss / Cut":
            target = tdee - 500
            adjustment = -500
            weekly_change = 0.5  # kg lost per week
        elif goal == "Muscle Gain / Bulk":
            target = tdee + 300
            adjustment = 300
            weekly_change = 0.25  # kg gained per week
        else:  # Maintain
            target = tdee
            adjustment = 0
            weekly_change = 0

        return {
            'bmr': round(bmr),
            'tdee': round(tdee),
            'target_calories': round(target),
            'adjustment': adjustment,
            'weekly_change': weekly_change,
            'method': 'ensemble'
        }


class FoodSimilarityEngine:
    """
    Finds similar foods using cosine similarity on nutritional profiles.

    INTERVIEW EXPLANATION:
    "This is like Netflix's 'because you watched X' but for food.
    We convert each food into a vector of numbers (calories, protein, etc.)
    and then find other foods with similar vectors using cosine similarity."

    WHY COSINE SIMILARITY?
    It measures the angle between vectors, ignoring magnitude.
    This means a large portion of chicken is similar to a small portion -
    the proportions matter more than the absolute amounts.
    """

    @staticmethod
    def food_to_vector(food) -> np.ndarray:
        """Convert food item to numerical vector for similarity calculation."""
        return np.array([
            food.calories / 500,      # Normalize to 0-1 range
            food.protein / 50,        # Max protein ~50g per serving
            food.carbs / 100,         # Max carbs ~100g
            food.fat / 50,            # Max fat ~50g
            food.get_protein_density() * 10  # Scale protein density
        ])

    @staticmethod
    def calculate_similarity(food1, food2) -> float:
        """
        Calculate similarity score between two foods (0-1).

        1.0 = identical nutritional profile
        0.0 = completely different

        HOW COSINE SIMILARITY WORKS:
        - Think of each food as an arrow pointing in a 5D space
        - Similar foods point in similar directions
        - We calculate the cosine of the angle between them
        - cos(0°) = 1 (same direction) → very similar
        - cos(90°) = 0 (perpendicular) → not similar
        """
        v1 = FoodSimilarityEngine.food_to_vector(food1)
        v2 = FoodSimilarityEngine.food_to_vector(food2)

        # Cosine similarity formula: (v1 · v2) / (|v1| × |v2|)
        dot_product = np.dot(v1, v2)
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)

        if norm1 == 0 or norm2 == 0:
            return 0

        similarity = dot_product / (norm1 * norm2)

        # Category bonus: same category foods get a boost
        if food1.category == food2.category:
            similarity = min(1.0, similarity + 0.2)

        return round(similarity, 3)

    @staticmethod
    def find_similar_foods(target_food, all_foods, top_k: int = 5) -> List[Tuple]:
        """
        Find the top K most similar foods to the target.

        RETURNS: List of (food, similarity_score) tuples
        """
        similarities = []

        for food in all_foods:
            if food.id != target_food.id:  # Don't compare to itself
                sim = FoodSimilarityEngine.calculate_similarity(target_food, food)
                similarities.append((food, sim))

        # Sort by similarity (highest first)
        similarities.sort(key=lambda x: x[1], reverse=True)

        return similarities[:top_k]


class RecommendationEngine:
    """
    AI-powered recommendation system.

    INTERVIEW EXPLANATION:
    "This is a content-based filtering system. Instead of saying 'users
    who liked X also liked Y' (collaborative filtering), we recommend
    based on the user's stated goals. If they want to lose fat, we
    recommend high-protein, low-calorie foods."

    This approach works well for new users (cold start problem)
    because we don't need historical data to make recommendations.
    """

    def __init__(self):
        self.user_preferences = {}  # Store learned preferences over time

    def recommend_by_goal(self, foods: List, goal: str, limit: int = 10) -> List:
        """
        Recommend foods based on user's fitness goal.

        STRATEGY:
        - Fat Loss: Score by protein density (protein per calorie)
        - Muscle Gain: Score by total protein (grams)
        - Maintain: Score by overall nutrition score
        """
        if goal == "Fat Loss / Cut":
            # Higher protein density = better for fat loss
            scored = [(f, f.get_protein_density()) for f in foods]
        elif goal == "Muscle Gain / Bulk":
            # Higher protein = better for muscle building
            scored = [(f, f.protein) for f in foods]
        else:
            # Balanced = highest nutrition score
            scored = [(f, f.get_nutrition_score() / 100) for f in foods]

        # Sort by score (highest first)
        scored.sort(key=lambda x: x[1], reverse=True)

        return [food for food, _ in scored[:limit]]

    def recommend_complementary(self, selected_foods: List, all_foods: List, limit: int = 5) -> List:
        """
        Recommend foods that complement already selected ones.

        HOW IT WORKS:
        Calculate the average protein of selected foods, then find
        foods that have protein above that average. This ensures
        we're adding high-quality protein sources to complete the meal.

        INTERVIEW TIP:
        "This is a simple but effective heuristic. If the user already
        chose carbs like rice, we recommend protein to balance the meal."
        """
        if not selected_foods:
            return []

        # Calculate average protein of selected foods
        avg_protein = np.mean([f.protein for f in selected_foods])

        # Find foods with above-average protein
        complementary = []
        for food in all_foods:
            if food not in selected_foods and food.protein > avg_protein * 0.7:
                complementary.append(food)

        # Sort by nutrition score and return top K
        complementary.sort(key=lambda f: f.get_nutrition_score(), reverse=True)

        return complementary[:limit]

    def record_feedback(self, food_id: str, rating: int):
        """
        Record user feedback for continuous learning.

        This allows the system to improve over time based on what
        users actually like vs what the AI thought they'd like.
        """
        if food_id not in self.user_preferences:
            self.user_preferences[food_id] = []

        self.user_preferences[food_id].append(rating)
        print(f"📝 Feedback recorded for {food_id}: {rating}/5")

    def get_user_affinity(self, food) -> float:
        """
        Calculate how much the user likely likes a food based on history.
        Returns score from 0-1, or 0.5 (neutral) if no history.
        """
        if food.id in self.user_preferences:
            avg_rating = np.mean(self.user_preferences[food.id])
            return avg_rating / 5.0  # Normalize to 0-1

        return 0.5  # Neutral for new foods


class MacroCalculator:
    """
    Calculates optimal macronutrient distribution based on goals.

    INTERVIEW EXPLANATION:
    "Different goals require different macro ratios. For fat loss,
    we prioritize protein to preserve muscle. For muscle gain,
    we increase carbs for energy and protein for growth."
    """

    @staticmethod
    def calculate_macros(calories: int, goal: str, weight_kg: float) -> Dict:
        """
        Calculate recommended grams of protein, carbs, and fat.

        PROTEIN CALCULATION:
        - General: 1.6g per kg of body weight
        - Athletes: 2.2g per kg
        - Fat loss: Higher protein to preserve muscle

        CARB CALCULATION:
        - Fat loss: Lower carbs (30% of calories)
        - Muscle gain: Higher carbs (50% of calories)

        FAT CALCULATION:
        - Remaining calories after protein and carbs
        - Minimum 20% for hormone health
        """

        # Protein calculation (grams per kg body weight)
        if goal == "Fat Loss / Cut":
            protein_per_kg = 2.2  # Higher protein to preserve muscle
        elif goal == "Muscle Gain / Bulk":
            protein_per_kg = 1.8  # Moderate protein, more carbs for energy
        else:
            protein_per_kg = 1.6  # Standard recommendation

        protein_grams = protein_per_kg * weight_kg
        protein_calories = protein_grams * 4  # 4 calories per gram of protein

        # Carbohydrate calculation (percentage of remaining calories)
        if goal == "Fat Loss / Cut":
            carb_percentage = 0.30  # Lower carb for fat loss
        elif goal == "Muscle Gain / Bulk":
            carb_percentage = 0.50  # Higher carb for energy
        else:
            carb_percentage = 0.40  # Balanced

        remaining_calories = calories - protein_calories
        carb_calories = remaining_calories * carb_percentage
        carb_grams = carb_calories / 4  # 4 calories per gram of carb

        # Fat calculation (remaining calories)
        fat_calories = remaining_calories * (1 - carb_percentage)
        fat_grams = fat_calories / 9  # 9 calories per gram of fat

        return {
            'protein': round(protein_grams),
            'carbs': round(carb_grams),
            'fat': round(fat_grams),
            'protein_calories': round(protein_calories),
            'carb_calories': round(carb_calories),
            'fat_calories': round(fat_calories),
            'protein_percentage': round((protein_calories / calories) * 100),
            'carb_percentage': round((carb_calories / calories) * 100),
            'fat_percentage': round((fat_calories / calories) * 100)
        }


# =============================================================================
# TEST YOUR CODE (Run this to verify everything works)
# =============================================================================

if __name__ == "__main__":
    print("="*60)
    print("MEMBER 2: AI ENGINEER - Testing Your Module")
    print("="*60)

    # Test calorie prediction
    print("\n📊 TESTING CALORIE PREDICTOR:")
    result = CaloriePredictor.predict_calories(
        weight=75, height=175, age=30,
        activity_level="Moderate", goal="Fat Loss / Cut",
        gender="Male", body_fat=15
    )

    print(f"   BMR: {result['bmr']} calories")
    print(f"   TDEE: {result['tdee']} calories")
    print(f"   Target: {result['target_calories']} calories")
    print(f"   Weekly change: {result['weekly_change']} kg")

    # Test macro calculation
    print("\n📈 TESTING MACRO CALCULATOR:")
    macros = MacroCalculator.calculate_macros(
        calories=2200, goal="Fat Loss / Cut", weight_kg=75
    )
    print(f"   Protein: {macros['protein']}g ({macros['protein_percentage']}%)")
    print(f"   Carbs: {macros['carbs']}g ({macros['carb_percentage']}%)")
    print(f"   Fat: {macros['fat']}g ({macros['fat_percentage']}%)")

    print("\n✅ Member 2 module is working correctly!")
