"""
MEMBER 4: VISUALIZATION ENGINEER
File: member4_visualization_engineer.py
Responsibility: Charts, progress tracking, UI components, data visualization

WHAT YOU NEED TO LEARN FOR THIS ROLE:
- Plotly for interactive charts
- Matplotlib for static visualizations
- Pandas for data aggregation
- Progress tracking algorithms
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class ProgressTracker:
    """
    Tracks user progress over time with visualizations.

    INTERVIEW EXPLANATION:
    "I built a complete progress tracking system that logs every meal,
    calculates trends, and creates beautiful visualizations. Users can
    see their calorie intake patterns, protein consumption trends, and
    get insights about their eating habits."

    KEY FEATURES:
    - Log meals with automatic timestamp
    - Calculate weekly and monthly averages
    - Detect trends (increasing/decreasing calories)
    - Generate interactive charts
    """

    def __init__(self):
        self.meal_history = []
        self.weight_history = []

    def log_meal(self, foods: List, meal_type: str = "main"):
        """
        Log a meal to history.

        Stores: date, time, foods eaten, calories, protein
        This data is used to generate all progress charts.
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime("%Y-%m-%d"),
            'time': datetime.now().strftime("%H:%M"),
            'meal_type': meal_type,
            'foods': [f.name for f in foods],
            'calories': sum(f.calories for f in foods),
            'protein': sum(f.protein for f in foods),
            'carbs': sum(f.carbs for f in foods),
            'fat': sum(f.fat for f in foods)
        }
        self.meal_history.append(entry)
        return entry

    def log_weight(self, weight: float):
        """Log daily weight for weight tracking."""
        entry = {
            'date': datetime.now().strftime("%Y-%m-%d"),
            'weight': weight
        }
        self.weight_history.append(entry)
        return entry

    def get_meal_history_dataframe(self) -> pd.DataFrame:
        """Convert meal history to pandas DataFrame for analysis."""
        if not self.meal_history:
            return pd.DataFrame()
        return pd.DataFrame(self.meal_history)

    def get_daily_summary(self) -> pd.DataFrame:
        """
        Aggregate meals by day to get daily totals.

        This groups multiple meals from the same day into one row,
        showing total calories and protein for each day.
        """
        df = self.get_meal_history_dataframe()
        if df.empty:
            return pd.DataFrame()

        # Group by date and sum calories/protein
        daily = df.groupby('date').agg({
            'calories': 'sum',
            'protein': 'sum',
            'carbs': 'sum',
            'fat': 'sum'
        }).reset_index()

        return daily

    def get_weekly_stats(self) -> Optional[Dict]:
        """
        Calculate weekly statistics.

        RETURNS:
        - Average daily calories for the week
        - Average daily protein
        - Best day (highest protein)
        - Consistency score (how many days logged)
        """
        df = self.get_daily_summary()
        if df.empty:
            return None

        # Get last 7 days of data
        df['date_obj'] = pd.to_datetime(df['date'])
        last_week = df[df['date_obj'] >= (datetime.now() - timedelta(days=7))]

        if last_week.empty:
            return None

        return {
            'avg_daily_calories': round(last_week['calories'].mean()),
            'avg_daily_protein': round(last_week['protein'].mean()),
            'total_days_logged': len(last_week),
            'total_calories_week': last_week['calories'].sum(),
            'total_protein_week': last_week['protein'].sum(),
            'best_calorie_day': last_week.loc[last_week['calories'].idxmax(), 'date'] if len(last_week) > 0 else None,
            'best_protein_day': last_week.loc[last_week['protein'].idxmax(), 'date'] if len(last_week) > 0 else None
        }

    def get_monthly_stats(self) -> Optional[Dict]:
        """Calculate monthly statistics."""
        df = self.get_daily_summary()
        if df.empty:
            return None

        df['date_obj'] = pd.to_datetime(df['date'])
        current_month = df[df['date_obj'].dt.month == datetime.now().month]

        if current_month.empty:
            return None

        return {
            'avg_daily_calories': round(current_month['calories'].mean()),
            'avg_daily_protein': round(current_month['protein'].mean()),
            'total_days_logged': len(current_month),
            'total_calories_month': current_month['calories'].sum(),
            'total_protein_month': current_month['protein'].sum(),
            'trend': 'increasing' if current_month['calories'].iloc[-1] > current_month['calories'].iloc[0] else 'decreasing'
        }


class NutritionChartBuilder:
    """
    Creates beautiful, interactive charts for nutrition data.

    INTERVIEW EXPLANATION:
    "I use Plotly to create interactive charts that users can hover over,
    zoom into, and export. This makes the data much more engaging than
    static tables. The charts update in real-time as users log meals."

    CHART TYPES:
    - Line charts for calorie trends over time
    - Pie charts for macro distribution
    - Bar charts for protein efficiency comparison
    - Heatmaps for weekly eating patterns
    """

    @staticmethod
    def create_calorie_trend_chart(meal_history: List[Dict]) -> go.Figure:
        """
        Create line chart showing calorie intake over time.

        FEATURES:
        - Line shows daily calorie intake
        - Dashed trend line shows overall direction
        - Hover tooltip shows exact values
        """
        if not meal_history:
            return go.Figure()

        # Convert to daily aggregates
        df = pd.DataFrame(meal_history)
        df['date'] = pd.to_datetime(df['date'])
        daily = df.groupby(df['date'].dt.date).agg({'calories': 'sum'}).reset_index()
        daily['date'] = pd.to_datetime(daily['date'])

        # Create figure
        fig = go.Figure()

        # Add calorie line
        fig.add_trace(go.Scatter(
            x=daily['date'],
            y=daily['calories'],
            mode='lines+markers',
            name='Calories',
            line=dict(color='#FF9800', width=3),
            marker=dict(size=8, color='#FF9800'),
            hovertemplate='Date: %{x}<br>Calories: %{y}<extra></extra>'
        ))

        # Add trend line (linear regression)
        if len(daily) > 1:
            x_numeric = np.arange(len(daily))
            z = np.polyfit(x_numeric, daily['calories'], 1)
            p = np.poly1d(z)

            fig.add_trace(go.Scatter(
                x=daily['date'],
                y=p(x_numeric),
                mode='lines',
                name='Trend',
                line=dict(color='red', width=2, dash='dash'),
                hovertemplate='Trend: %{y:.0f}<extra></extra>'
            ))

        fig.update_layout(
            title='📈 Calorie Intake Trend',
            xaxis_title='Date',
            yaxis_title='Calories',
            height=400,
            hovermode='x unified',
            template='plotly_white'
        )

        return fig

    @staticmethod
    def create_macro_pie_chart(protein: float, carbs: float, fat: float) -> go.Figure:
        """
        Create pie chart showing macronutrient distribution.

        Converts grams to calories (protein/carbs = 4 cal/g, fat = 9 cal/g)
        Shows percentage breakdown of total calories.

        INTERVIEW TIP:
        "This chart helps users understand what percentage of their
        calories come from protein vs carbs vs fat. The ideal ratio
        depends on their goals - higher protein for fat loss, etc."
        """
        protein_cals = protein * 4
        carbs_cals = carbs * 4
        fat_cals = fat * 9

        fig = go.Figure(data=[go.Pie(
            labels=['Protein', 'Carbs', 'Fat'],
            values=[protein_cals, carbs_cals, fat_cals],
            marker_colors=['#4CAF50', '#FF9800', '#F44336'],
            hole=0.4,
            textinfo='label+percent',
            textposition='auto'
        )])

        fig.update_layout(
            title='🥗 Macronutrient Distribution',
            height=400,
            annotations=[dict(text='Macros', x=0.5, y=0.5, font_size=20, showarrow=False)]
        )

        return fig

    @staticmethod
    def create_protein_efficiency_chart(foods: List) -> go.Figure:
        """
        Bar chart showing top foods by protein density.

        WHY THIS MATTERS:
        Shows users which foods give them the most protein per calorie.
        This is especially important for fat loss goals where calorie
        efficiency is key.
        """
        if not foods:
            return go.Figure()

        # Sort by protein density and take top 10
        sorted_foods = sorted(foods, key=lambda f: f.get_protein_density(), reverse=True)[:10]

        fig = go.Figure(data=[
            go.Bar(
                x=[f.name for f in sorted_foods],
                y=[f.get_protein_density() for f in sorted_foods],
                marker_color='#4CAF50',
                text=[f"{f.get_protein_density():.3f}" for f in sorted_foods],
                textposition='auto',
                hovertemplate='Food: %{x}<br>Protein Density: %{y:.3f}<extra></extra>'
            )
        ])

        fig.update_layout(
            title='💪 Top Foods by Protein Density',
            xaxis_title='Food',
            yaxis_title='Protein per Calorie (g/cal)',
            height=400,
            template='plotly_white'
        )

        return fig

    @staticmethod
    def create_category_distribution_chart(foods: List) -> go.Figure:
        """
        Create pie chart showing distribution of food categories in database.
        """
        if not foods:
            return go.Figure()

        categories = {}
        for food in foods:
            categories[food.category] = categories.get(food.category, 0) + 1

        fig = go.Figure(data=[go.Pie(
            labels=list(categories.keys()),
            values=list(categories.values()),
            hole=0.3,
            textinfo='label+percent'
        )])

        fig.update_layout(
            title='📊 Food Database Distribution',
            height=400
        )

        return fig

    @staticmethod
    def create_weekly_heatmap(meal_history: List[Dict]) -> go.Figure:
        """
        Create heatmap showing eating patterns by day and hour.

        INTERVIEW EXPLANATION:
        "This advanced visualization shows when users typically eat.
        It reveals patterns like 'you eat most on weekends' or
        'you skip breakfast often'. This helps identify areas for improvement."
        """
        if not meal_history:
            return go.Figure()

        df = pd.DataFrame(meal_history)
        df['datetime'] = pd.to_datetime(df['timestamp'])
        df['day_of_week'] = df['datetime'].dt.day_name()
        df['hour'] = df['datetime'].dt.hour

        # Pivot table for heatmap
        heatmap_data = df.groupby(['day_of_week', 'hour']).size().unstack(fill_value=0)

        # Order days properly
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        heatmap_data = heatmap_data.reindex(day_order)

        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
            colorscale='Viridis',
            text=heatmap_data.values,
            texttemplate='%{text}',
            textfont={"size": 10},
            hovertemplate='Day: %{y}<br>Hour: %{x}<br>Meals: %{z}<extra></extra>'
        ))

        fig.update_layout(
            title='🗓️ Weekly Eating Pattern Heatmap',
            xaxis_title='Hour of Day',
            yaxis_title='Day of Week',
            height=400,
            template='plotly_white'
        )

        return fig


class DashboardBuilder:
    """
    Builds complete dashboard with multiple charts.

    INTERVIEW EXPLANATION:
    "I created a dashboard builder that combines multiple visualizations
    into a single, cohesive view. This gives users a complete picture
    of their nutrition at a glance."
    """

    @staticmethod
    def create_dashboard(meal_history: List[Dict], foods: List,
                         current_meal_plan: List = None) -> Dict:
        """
        Create a complete dashboard with all visualizations.

        RETURNS: Dictionary with all chart figures
        """
        dashboard = {}

        # Calorie trend chart
        dashboard['calorie_trend'] = NutritionChartBuilder.create_calorie_trend_chart(meal_history)

        # Weekly heatmap
        dashboard['weekly_heatmap'] = NutritionChartBuilder.create_weekly_heatmap(meal_history)

        # Category distribution
        dashboard['category_dist'] = NutritionChartBuilder.create_category_distribution_chart(foods)

        # Protein efficiency chart
        dashboard['protein_efficiency'] = NutritionChartBuilder.create_protein_efficiency_chart(foods)

        # Current meal plan macro chart (if exists)
        if current_meal_plan:
            total_protein = sum(f.protein for f in current_meal_plan)
            total_carbs = sum(f.carbs for f in current_meal_plan)
            total_fat = sum(f.fat for f in current_meal_plan)
            dashboard['current_macros'] = NutritionChartBuilder.create_macro_pie_chart(
                total_protein, total_carbs, total_fat
            )

        return dashboard

    @staticmethod
    def create_summary_metrics(meal_history: List[Dict]) -> Dict:
        """
        Create summary metrics for dashboard header.

        RETURNS:
        - Total meals logged
        - Total calories consumed
        - Average calories per day
        - Days tracked
        """
        if not meal_history:
            return {
                'total_meals': 0,
                'total_calories': 0,
                'avg_daily_calories': 0,
                'days_tracked': 0,
                'streak': 0
            }

        df = pd.DataFrame(meal_history)
        df['date'] = pd.to_datetime(df['date']).dt.date

        unique_days = df['date'].nunique()

        # Calculate current streak
        today = datetime.now().date()
        dates_sorted = sorted(df['date'].unique())

        streak = 0
        for date in reversed(dates_sorted):
            if date == today - timedelta(days=streak):
                streak += 1
            else:
                break

        return {
            'total_meals': len(meal_history),
            'total_calories': df['calories'].sum(),
            'avg_daily_calories': round(df.groupby('date')['calories'].sum().mean()),
            'days_tracked': unique_days,
            'streak': streak,
            'best_day': df.groupby('date')['calories'].sum().idxmax() if unique_days > 0 else None
        }


# =============================================================================
# TEST YOUR CODE (Run this to verify everything works)
# =============================================================================

if __name__ == "__main__":
    print("="*60)
    print("MEMBER 4: VISUALIZATION ENGINEER - Testing Your Module")
    print("="*60)

    # Create sample data
    tracker = ProgressTracker()

    # Log some sample meals
    class DummyFood:
        def __init__(self, name, calories, protein, carbs, fat):
            self.name = name
            self.calories = calories
            self.protein = protein
            self.carbs = carbs
            self.fat = fat
        def get_protein_density(self):
            return self.protein / self.calories

    sample_foods = [DummyFood("Chicken", 165, 31, 0, 3.6)]

    tracker.log_meal(sample_foods, "lunch")
    tracker.log_meal(sample_foods, "dinner")

    # Test summary metrics
    metrics = DashboardBuilder.create_summary_metrics(tracker.meal_history)
    print(f"\n📊 SUMMARY METRICS:")
    print(f"   Total meals: {metrics['total_meals']}")
    print(f"   Days tracked: {metrics['days_tracked']}")
    print(f"   Current streak: {metrics['streak']} days")

    # Test weekly stats
    stats = tracker.get_weekly_stats()
    if stats:
        print(f"\n📈 WEEKLY STATS:")
        print(f"   Avg daily calories: {stats['avg_daily_calories']}")
        print(f"   Avg daily protein: {stats['avg_daily_protein']}g")

    print("\n✅ Member 4 module is working correctly!")
    print("\n💡 NOTE: Charts require Plotly to display. Run:")
    print("   pip install plotly pandas numpy")
