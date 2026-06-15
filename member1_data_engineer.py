"""
MEMBER 1: DATA ENGINEER
File: member1_data_engineer.py
Responsibility: Food database management, data storage, CSV operations

WHAT YOU NEED TO LEARN FOR THIS ROLE:
- Pandas for data manipulation
- JSON for data serialization
- File I/O operations
- Data validation techniques
"""

import pandas as pd
import json
import hashlib
import os
from typing import List, Dict, Optional
from datetime import datetime


class FoodItem:
    """
    Represents a single food item with complete nutritional data.

    INTERVIEW EXPLANATION:
    "This is our core data model. Each food item in our database becomes
    an instance of this class. I designed it to be extensible - we can
    easily add new nutritional fields like vitamins or minerals later."
    """

    def __init__(self, name: str, calories: int, protein: float, carbs: float, fat: float,
                 fiber: float = 0.0, sugar: float = 0.0, category: str = "general",
                 serving_size: str = "1 serving", price: float = 0.0):

        # Basic nutritional facts (required)
        self.name = name
        self.calories = calories
        self.protein = protein
        self.carbs = carbs
        self.fat = fat

        # Optional fields for advanced tracking
        self.fiber = fiber
        self.sugar = sugar
        self.category = category
        self.serving_size = serving_size
        self.price = price

        # Generate a unique ID using hash of name + calories
        # This ensures each food has a consistent identifier
        self.id = hashlib.md5(f"{name}_{calories}".encode()).hexdigest()[:8]

        # Tracking fields (will be updated as users interact)
        self.times_selected = 0
        self.average_rating = 0.0

    def get_protein_density(self) -> float:
        """
        Calculate protein grams per calorie.

        WHY THIS MATTERS:
        When someone wants to lose fat but keep muscle, they want foods with
        HIGH protein density - lots of protein for few calories.

        Example: Chicken breast has 31g protein / 165 cal = 0.188
                 White rice has 4g protein / 205 cal = 0.020
        So chicken is 9x better for protein efficiency!
        """
        if self.calories == 0:
            return 0
        return round(self.protein / self.calories, 3)

    def get_nutrition_score(self) -> float:
        """
        Calculate overall health score (0-100).

        FORMULA:
        + Protein (up to 40 points)
        + Fiber (up to 30 points, multiplied by 3 because fiber is important)
        - Sugar (subtract up to 20 points)

        INTERVIEW TIP:
        "I created a proprietary scoring algorithm that balances positive
        nutrients (protein, fiber) against negative ones (sugar). This
        helps our AI rank foods by overall healthiness."
        """
        score = 0

        # Positive contributions
        score += min(self.protein, 40)  # Max 40 points for protein
        score += min(self.fiber * 3, 30)  # Max 30 points for fiber (weighted)

        # Negative contributions
        score -= min(self.sugar, 20)  # Subtract up to 20 points for sugar

        return max(0, min(100, score))  # Clamp between 0 and 100

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization (saving to files)."""
        return {
            'id': self.id,
            'name': self.name,
            'calories': self.calories,
            'protein': self.protein,
            'carbs': self.carbs,
            'fat': self.fat,
            'fiber': self.fiber,
            'sugar': self.sugar,
            'category': self.category,
            'serving_size': self.serving_size,
            'price': self.price,
            'protein_density': self.get_protein_density(),
            'nutrition_score': self.get_nutrition_score(),
            'times_selected': self.times_selected,
            'average_rating': self.average_rating
        }

    def update_rating(self, rating: int):
        """Update average rating when user provides feedback."""
        total = self.average_rating * self.times_selected
        self.times_selected += 1
        self.average_rating = round((total + rating) / self.times_selected, 2)

    def __str__(self):
        return f"{self.name} ({self.calories} cal, {self.protein}g protein)"


class DatabaseManager:
    """
    Handles all data persistence operations.

    SINGLE RESPONSIBILITY PRINCIPLE:
    This class ONLY handles saving/loading data. It doesn't know about
    AI or optimization. If we switch from CSV to a real database like
    PostgreSQL, only this class needs to change!
    """

    @staticmethod
    def create_complete_database() -> List[FoodItem]:
        """
        Create the initial food database with 25+ items.

        WHY THESE SPECIFIC FOODS?
        I selected common, nutritious foods that cover all categories:
        - Lean proteins (chicken, fish, eggs)
        - Complex carbs (rice, quinoa, sweet potatoes)
        - Healthy fats (avocado, nuts, olive oil)
        - Vegetables (broccoli, spinach)
        - Fruits (apples, bananas)
        - Dairy (yogurt, cottage cheese)
        """
        foods = [
            # PROTEIN SOURCES (High protein, essential for muscle)
            FoodItem("🍗 Grilled Chicken Breast", 165, 31.0, 0.0, 3.6, 0.0, 0.0, "protein", "100g", 2.50),
            FoodItem("🐟 Salmon Fillet", 208, 20.0, 0.0, 14.0, 0.0, 0.0, "protein", "100g", 4.50),
            FoodItem("🥩 Lean Beef Steak", 250, 26.0, 0.0, 15.0, 0.0, 0.0, "protein", "100g", 3.80),
            FoodItem("🥚 Eggs (2 large)", 155, 13.0, 1.1, 11.0, 0.0, 0.0, "protein", "2 eggs", 0.60),
            FoodItem("💪 Whey Protein", 120, 24.0, 3.0, 1.5, 0.0, 1.0, "supplement", "1 scoop", 1.50),
            FoodItem("🌱 Tofu", 144, 15.0, 4.0, 8.0, 2.0, 1.0, "protein", "100g", 1.50),
            FoodItem("🦃 Turkey Breast", 135, 30.0, 0.0, 1.5, 0.0, 0.0, "protein", "100g", 2.80),
            FoodItem("🐟 Tuna (canned)", 120, 26.0, 0.0, 1.0, 0.0, 0.0, "protein", "1 can", 1.80),

            # DAIRY (Calcium and protein)
            FoodItem("🥛 Greek Yogurt", 100, 17.0, 6.0, 0.0, 0.0, 5.0, "dairy", "170g", 1.20),
            FoodItem("🧀 Cottage Cheese", 110, 13.0, 5.0, 4.5, 0.0, 4.0, "dairy", "100g", 0.90),
            FoodItem("🥛 Milk (2%)", 122, 8.0, 12.0, 5.0, 0.0, 12.0, "dairy", "1 cup", 0.40),

            # COMPLEX CARBOHYDRATES (Energy for workouts)
            FoodItem("🍚 Brown Rice", 215, 5.0, 45.0, 1.5, 3.5, 0.5, "carb", "1 cup", 0.50),
            FoodItem("🌾 Quinoa", 222, 8.0, 39.0, 4.0, 5.0, 1.5, "carb", "1 cup", 1.20),
            FoodItem("🍠 Sweet Potato", 103, 2.0, 24.0, 0.2, 4.0, 7.0, "carb", "1 medium", 0.80),
            FoodItem("🥣 Oatmeal", 150, 5.0, 27.0, 3.0, 4.0, 1.0, "carb", "0.5 cup", 0.30),
            FoodItem("🍞 Whole Wheat Bread", 79, 4.0, 14.0, 1.0, 2.0, 2.0, "carb", "1 slice", 0.25),
            FoodItem("🥔 Potato", 161, 4.0, 37.0, 0.2, 4.0, 2.0, "carb", "1 medium", 0.40),

            # VEGETABLES (Vitamins and fiber)
            FoodItem("🥦 Broccoli", 55, 3.7, 11.0, 0.6, 5.0, 2.0, "vegetable", "1 cup", 0.60),
            FoodItem("🥬 Spinach", 23, 2.9, 3.6, 0.4, 2.2, 0.4, "vegetable", "2 cups", 0.50),
            FoodItem("🥒 Kale", 33, 3.0, 6.0, 0.5, 2.5, 0.8, "vegetable", "1 cup", 0.70),
            FoodItem("🫑 Bell Peppers", 31, 1.0, 6.0, 0.3, 2.0, 4.0, "vegetable", "1 medium", 0.80),

            # HEALTHY FATS (Essential for hormones)
            FoodItem("🥑 Avocado", 234, 2.9, 12.0, 21.0, 10.0, 1.0, "fat", "1 medium", 1.50),
            FoodItem("🌰 Almonds", 207, 7.5, 8.0, 18.0, 4.0, 1.5, "fat", "0.25 cup", 1.00),
            FoodItem(" Olive Oil", 119, 0.0, 0.0, 13.5, 0.0, 0.0, "fat", "1 tbsp", 0.30),
            FoodItem("🥜 Peanut Butter", 188, 8.0, 6.0, 16.0, 2.0, 3.0, "fat", "2 tbsp", 0.40),

            # FRUITS (Natural energy and vitamins)
            FoodItem("🍎 Apple", 95, 0.5, 25.0, 0.3, 4.4, 19.0, "fruit", "1 medium", 0.50),
            FoodItem("🍌 Banana", 105, 1.3, 27.0, 0.4, 3.1, 14.0, "fruit", "1 medium", 0.30),
            FoodItem("🫐 Blueberries", 85, 1.1, 21.0, 0.5, 3.6, 15.0, "fruit", "1 cup", 2.00),
            FoodItem("🍊 Orange", 62, 1.2, 15.0, 0.2, 3.1, 12.0, "fruit", "1 medium", 0.60),
        ]

        return foods

    @staticmethod
    def save_to_csv(foods: List[FoodItem], filename: str = "food_database.csv"):
        """Save food database to CSV file for backup/analysis."""
        data = [f.to_dict() for f in foods]
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        print(f"✅ Saved {len(foods)} foods to {filename}")
        return filename

    @staticmethod
    def load_from_csv(filename: str = "food_database.csv") -> Optional[List[FoodItem]]:
        """Load food database from CSV file."""
        if not os.path.exists(filename):
            print(f"⚠️ File {filename} not found")
            return None

        df = pd.read_csv(filename)
        foods = []

        for _, row in df.iterrows():
            food = FoodItem(
                name=row['name'],
                calories=int(row['calories']),
                protein=float(row['protein']),
                carbs=float(row['carbs']),
                fat=float(row['fat']),
                fiber=float(row.get('fiber', 0)),
                sugar=float(row.get('sugar', 0)),
                category=row.get('category', 'general')
            )
            foods.append(food)

        print(f"✅ Loaded {len(foods)} foods from {filename}")
        return foods

    @staticmethod
    def save_user_profile(user_data: Dict, filename: str = "user_profile.json"):
        """Save user profile to JSON file."""
        user_data['last_saved'] = datetime.now().isoformat()
        with open(filename, 'w') as f:
            json.dump(user_data, f, indent=2)
        print(f"✅ User profile saved to {filename}")

    @staticmethod
    def load_user_profile(filename: str = "user_profile.json") -> Dict:
        """Load user profile from JSON file."""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                return json.load(f)
        return {}

    @staticmethod
    def save_meal_history(history: List[Dict], filename: str = "meal_history.json"):
        """Save meal history for progress tracking."""
        with open(filename, 'w') as f:
            json.dump(history, f, indent=2)
        print(f"✅ Meal history saved to {filename}")

    @staticmethod
    def load_meal_history(filename: str = "meal_history.json") -> List[Dict]:
        """Load meal history from file."""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                return json.load(f)
        return []

    @staticmethod
    def get_database_statistics(foods: List[FoodItem]) -> Dict:
        """
        Generate statistics about the food database.

        INTERVIEW TIP:
        "I implemented analytics functions to understand our data better.
        This helps the team know things like 'what's the average protein
        content across all foods?' or 'how many high-protein options do we have?'"
        """
        if not foods:
            return {}

        # Category distribution
        categories = {}
        for food in foods:
            categories[food.category] = categories.get(food.category, 0) + 1

        # Calculate averages
        avg_calories = sum(f.calories for f in foods) / len(foods)
        avg_protein = sum(f.protein for f in foods) / len(foods)

        # Count special foods
        high_protein = len([f for f in foods if f.protein > 20])
        low_carb = len([f for f in foods if f.carbs < 10])

        return {
            'total_foods': len(foods),
            'categories': categories,
            'avg_calories': round(avg_calories, 1),
            'avg_protein': round(avg_protein, 1),
            'high_protein_foods': high_protein,
            'low_carb_foods': low_carb,
            'unique_categories': len(categories)
        }


# =============================================================================
# TEST YOUR CODE (Run this to verify everything works)
# =============================================================================

if __name__ == "__main__":
    print("="*60)
    print("MEMBER 1: DATA ENGINEER - Testing Your Module")
    print("="*60)

    # Create database
    db = DatabaseManager()
    foods = db.create_complete_database()
    print(f"\n✅ Created {len(foods)} food items")

    # Show statistics
    stats = db.get_database_statistics(foods)
    print(f"\n📊 DATABASE STATISTICS:")
    print(f"   Total foods: {stats['total_foods']}")
    print(f"   Categories: {stats['unique_categories']}")
    print(f"   Avg calories: {stats['avg_calories']}")
    print(f"   Avg protein: {stats['avg_protein']}g")

    # Show sample foods
    print(f"\n🍽️ SAMPLE FOODS:")
    for food in foods[:5]:
        print(f"   {food}")

    # Test protein density calculation
    print(f"\n💪 PROTEIN DENSITY EXAMPLES:")
    chicken = foods[0]
    print(f"   {chicken.name}: {chicken.get_protein_density()} g protein per calorie")

    # Save to CSV
    db.save_to_csv(foods, "test_foods.csv")

    print(f"\n✅ Member 1 module is working correctly!")
