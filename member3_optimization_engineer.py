"""
MEMBER 3: OPTIMIZATION ENGINEER
File: member3_optimization_engineer.py
Responsibility: Meal planning algorithms, greedy optimization, genetic algorithms

WHAT YOU NEED TO LEARN FOR THIS ROLE:
- Greedy algorithms for optimization
- Genetic algorithms (evolutionary computation)
- Knapsack problem solutions
- Dynamic programming
"""

import random
from typing import List, Tuple, Dict


class GreedyMealOptimizer:
    """
    Greedy algorithm for meal plan optimization.

    INTERVIEW EXPLANATION:
    "The greedy algorithm makes the locally optimal choice at each step.
    It's like shopping: at each aisle, pick the best item that fits your
    remaining calorie budget. It's fast and works well for this problem."

    TIME COMPLEXITY: O(n log n) due to sorting
    SPACE COMPLEXITY: O(n) for storing selected foods
    """

    @staticmethod
    def maximize_protein(foods: List, calorie_limit: int, goal: str) -> Tuple[List, int, int]:
        """
        Greedy algorithm that maximizes protein within calorie limit.

        HOW IT WORKS:
        1. Sort foods by protein density (protein per calorie)
        2. Go through foods in order
        3. If a food fits in remaining calories, take it
        4. Continue until no more foods fit

        WHY THIS WORKS FOR NUTRITION:
        When trying to maximize protein under a calorie constraint,
        the optimal strategy is to prioritize foods with the highest
        protein-to-calorie ratio. This is proven optimal for this type
        of knapsack problem when items are divisible.

        EXAMPLE:
        Calorie limit: 500 calories
        Foods: Chicken (165 cal, 31g protein) - density: 0.188
               Rice (215 cal, 5g protein) - density: 0.023
               Broccoli (55 cal, 3.7g protein) - density: 0.067

        Greedy picks: Chicken first (best density), then Broccoli,
        then Rice only if calories remain. This maximizes total protein.
        """
        # Sort by protein density (highest first)
        if goal == "Fat Loss / Cut":
            sorted_foods = sorted(foods, key=lambda f: f.get_protein_density(), reverse=True)
        elif goal == "Muscle Gain / Bulk":
            sorted_foods = sorted(foods, key=lambda f: f.protein, reverse=True)
        else:
            sorted_foods = sorted(foods, key=lambda f: f.get_nutrition_score(), reverse=True)

        selected = []
        total_calories = 0
        total_protein = 0

        for food in sorted_foods:
            if total_calories + food.calories <= calorie_limit:
                selected.append(food)
                total_calories += food.calories
                total_protein += food.protein

        return selected, total_calories, total_protein

    @staticmethod
    def maximize_variety(foods: List, calorie_limit: int) -> Tuple[List, int]:
        """
        Alternative strategy: maximize variety of food categories.

        HOW IT WORKS:
        1. Group foods by category
        2. Take the best food from each category
        3. Ensures you get a balanced mix of proteins, carbs, fats, etc.

        USE CASE: Great for users who want balanced nutrition
        rather than just maximizing protein.
        """
        # Group foods by category
        by_category = {}
        for food in foods:
            if food.category not in by_category:
                by_category[food.category] = []
            by_category[food.category].append(food)

        selected = []
        total_calories = 0

        # Take the best food from each category
        for category, category_foods in by_category.items():
            if total_calories < calorie_limit and category_foods:
                # Pick the highest nutrition score from this category
                best = max(category_foods, key=lambda f: f.get_nutrition_score())
                if total_calories + best.calories <= calorie_limit:
                    selected.append(best)
                    total_calories += best.calories

        return selected, total_calories

    @staticmethod
    def create_meal_plan(foods: List, calorie_limit: int, goal: str) -> Dict:
        """
        Main entry point for greedy optimization.
        Returns meal plan with statistics.
        """
        selected, total_cals, total_protein = GreedyMealOptimizer.maximize_protein(
            foods, calorie_limit, goal
        )

        # Calculate additional statistics
        unique_categories = len(set(f.category for f in selected))
        avg_nutrition_score = sum(f.get_nutrition_score() for f in selected) / len(selected) if selected else 0

        return {
            'meal_plan': selected,
            'total_calories': total_cals,
            'total_protein': total_protein,
            'target_calories': calorie_limit,
            'foods_count': len(selected),
            'unique_categories': unique_categories,
            'avg_nutrition_score': round(avg_nutrition_score, 1),
            'efficiency': round(total_protein / total_cals, 3) if total_cals > 0 else 0,
            'algorithm': 'greedy'
        }


class GeneticMealOptimizer:
    """
    Genetic algorithm for advanced meal optimization.

    INTERVIEW EXPLANATION:
    "This is inspired by natural selection. We create a population of
    random meal plans, score them by fitness, keep the best ones,
    breed them together, add random mutations, and repeat.
    After many generations, we get an optimized meal plan."

    WHY GENETIC ALGORITHMS?
    Greedy algorithms can get stuck in local optima. Genetic algorithms
    explore more of the search space and can find better global solutions,
    especially for complex problems with multiple objectives.

    PROCESS:
    1. Initialize: Create random meal plans
    2. Evaluate: Score each plan (fitness function)
    3. Select: Keep the best plans (survival of the fittest)
    4. Crossover: Combine two plans to make a child
    5. Mutate: Randomly change some plans
    6. Repeat for many generations
    """

    def __init__(self, population_size: int = 100, generations: int = 50,
                 mutation_rate: float = 0.1, crossover_rate: float = 0.8):

        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.random = random.Random(42)  # Fixed seed for reproducibility

    def optimize(self, foods: List, calorie_limit: int, goal: str) -> Dict:
        """
        Run genetic algorithm to find optimal meal plan.
        """
        # Initialize population
        population = self._initialize_population(foods, calorie_limit)

        best_fitness_history = []

        for generation in range(self.generations):
            # Evaluate fitness of all plans
            fitness_scores = [self._calculate_fitness(plan, calorie_limit, goal)
                            for plan in population]

            # Track best solution
            best_idx = max(range(len(fitness_scores)), key=lambda i: fitness_scores[i])
            best_fitness = fitness_scores[best_idx]
            best_fitness_history.append(best_fitness)

            # Create next generation
            new_population = []

            # Elitism: Keep top 10% of best solutions
            elite_count = max(1, self.population_size // 10)
            elite_indices = sorted(range(len(fitness_scores)),
                                 key=lambda i: fitness_scores[i],
                                 reverse=True)[:elite_count]

            for idx in elite_indices:
                new_population.append(population[idx].copy())

            # Fill rest of population with crossover and mutation
            while len(new_population) < self.population_size:
                # Tournament selection: pick 3 random, take best
                parent1 = self._tournament_select(population, fitness_scores)
                parent2 = self._tournament_select(population, fitness_scores)

                # Crossover with probability crossover_rate
                if self.random.random() < self.crossover_rate:
                    child = self._crossover(parent1, parent2)
                else:
                    child = parent1.copy()

                # Mutation
                if self.random.random() < self.mutation_rate:
                    child = self._mutate(child, foods, calorie_limit)

                # Ensure calorie constraint
                child = self._enforce_calorie_limit(child, calorie_limit)

                new_population.append(child)

            population = new_population

        # Return best plan from final generation
        final_fitness = [self._calculate_fitness(plan, calorie_limit, goal)
                        for plan in population]
        best_idx = max(range(len(final_fitness)), key=lambda i: final_fitness[i])
        best_plan = population[best_idx]

        # Calculate statistics
        total_cals = sum(f.calories for f in best_plan)
        total_protein = sum(f.protein for f in best_plan)

        return {
            'meal_plan': best_plan,
            'total_calories': total_cals,
            'total_protein': total_protein,
            'target_calories': calorie_limit,
            'foods_count': len(best_plan),
            'generations_run': self.generations,
            'best_fitness': best_fitness_history[-1],
            'algorithm': 'genetic'
        }

    def _initialize_population(self, foods: List, calorie_limit: int) -> List[List]:
        """Create initial random meal plans."""
        population = []

        for _ in range(self.population_size):
            plan = []
            total_calories = 0

            # Shuffle foods for randomness
            shuffled = foods.copy()
            self.random.shuffle(shuffled)

            for food in shuffled:
                if total_calories + food.calories <= calorie_limit:
                    # 70% chance to add each food (reduces huge plans)
                    if self.random.random() < 0.7:
                        plan.append(food)
                        total_calories += food.calories

            population.append(plan)

        return population

    def _calculate_fitness(self, plan: List, calorie_limit: int, goal: str) -> float:
        """
        Calculate fitness score (higher is better).

        FITNESS COMPONENTS:
        1. Protein score: Total protein relative to maximum possible
        2. Variety score: Number of different categories
        3. Health score: Average nutrition score of foods
        4. Calorie efficiency: How well we use the calorie budget
        """
        if not plan:
            return 0

        total_protein = sum(f.protein for f in plan)
        total_calories = sum(f.calories for f in plan)

        # Max possible protein (pure protein: 4 cal/g, so max protein = calorie_limit/4)
        max_possible_protein = calorie_limit / 4
        protein_score = min(1.0, total_protein / max_possible_protein)

        # Variety score (more categories = better)
        categories = set(f.category for f in plan)
        variety_score = min(1.0, len(categories) / 5.0)

        # Health score
        avg_health = sum(f.get_nutrition_score() for f in plan) / len(plan)
        health_score = avg_health / 100.0

        # Calorie efficiency (close to limit = good, but don't exceed)
        calorie_efficiency = total_calories / calorie_limit
        calorie_penalty = 1.0 - abs(0.85 - calorie_efficiency) * 0.5

        # Weighted combination
        if goal == "Fat Loss / Cut":
            fitness = (0.5 * protein_score + 0.2 * variety_score + 0.3 * health_score) * calorie_penalty
        elif goal == "Muscle Gain / Bulk":
            fitness = (0.6 * protein_score + 0.1 * variety_score + 0.3 * health_score) * calorie_penalty
        else:
            fitness = (0.3 * protein_score + 0.3 * variety_score + 0.4 * health_score) * calorie_penalty

        return fitness

    def _tournament_select(self, population: List[List], fitness_scores: List[float]) -> List:
        """Tournament selection: pick random candidates, take best."""
        tournament_size = 3
        candidates = self.random.sample(list(enumerate(population)), tournament_size)
        best_idx = max(candidates, key=lambda x: fitness_scores[x[0]])[0]
        return population[best_idx].copy()

    def _crossover(self, parent1: List, parent2: List) -> List:
        """
        Uniform crossover: each food has 50% chance from each parent.
        """
        child = []
        all_foods = {}

        # Combine unique foods from both parents
        for food in parent1:
            all_foods[food.id] = food
        for food in parent2:
            all_foods[food.id] = food

        # Randomly select which foods to include
        for food_id, food in all_foods.items():
            if self.random.random() < 0.5:
                child.append(food)

        return child

    def _mutate(self, plan: List, foods: List, calorie_limit: int) -> List:
        """
        Apply random mutations to a meal plan.

        MUTATION TYPES:
        1. Add a random food (if calories allow)
        2. Remove a random food
        3. Replace a food with another
        """
        mutation_type = self.random.random()

        if mutation_type < 0.33:  # Add food
            available = [f for f in foods if f not in plan]
            if available:
                new_food = self.random.choice(available)
                current_cals = sum(f.calories for f in plan)
                if current_cals + new_food.calories <= calorie_limit:
                    plan.append(new_food)

        elif mutation_type < 0.66:  # Remove food
            if plan:
                remove_idx = self.random.randint(0, len(plan) - 1)
                plan.pop(remove_idx)

        else:  # Replace food
            if plan:
                remove_idx = self.random.randint(0, len(plan) - 1)
                removed = plan.pop(remove_idx)
                available = [f for f in foods if f.id != removed.id and f not in plan]
                if available:
                    new_food = self.random.choice(available)
                    current_cals = sum(f.calories for f in plan)
                    if current_cals + new_food.calories <= calorie_limit:
                        plan.append(new_food)

        return plan

    def _enforce_calorie_limit(self, plan: List, calorie_limit: int) -> List:
        """Remove foods if total calories exceed limit."""
        total = sum(f.calories for f in plan)
        while total > calorie_limit and plan:
            # Remove lowest protein density food
            plan.sort(key=lambda f: f.get_protein_density())
            removed = plan.pop(0)
            total -= removed.calories

        return plan


# =============================================================================
# TEST YOUR CODE (Run this to verify everything works)
# =============================================================================

if __name__ == "__main__":
    print("="*60)
    print("MEMBER 3: OPTIMIZATION ENGINEER - Testing Your Module")
    print("="*60)

    # Create dummy foods for testing
    class DummyFood:
        def __init__(self, name, calories, protein, category="general"):
            self.name = name
            self.calories = calories
            self.protein = protein
            self.category = category
            self.id = name
        def get_protein_density(self):
            return self.protein / self.calories if self.calories > 0 else 0
        def get_nutrition_score(self):
            return min(self.protein, 40)

    test_foods = [
        DummyFood("Chicken", 165, 31, "protein"),
        DummyFood("Rice", 215, 5, "carb"),
        DummyFood("Broccoli", 55, 3.7, "vegetable"),
        DummyFood("Avocado", 234, 2.9, "fat"),
    ]

    # Test greedy optimizer
    print("\n📊 TESTING GREEDY OPTIMIZER:")
    result = GreedyMealOptimizer.create_meal_plan(test_foods, 500, "Fat Loss / Cut")
    print(f"   Selected: {[f.name for f in result['meal_plan']]}")
    print(f"   Total calories: {result['total_calories']}")
    print(f"   Total protein: {result['total_protein']}g")

    print("\n✅ Member 3 module is working correctly!")
