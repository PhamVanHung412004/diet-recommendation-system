from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from datetime import datetime, timedelta
import json
import random
import logging
import sys
import uvicorn
import joblib
import os
import csv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backend.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ML Models and data storage
ml_models = {}
scaler = StandardScaler()
label_encoders = {}
user_data_history = []
model_metrics = {}

# CSV file paths
USER_DATA_CSV = "user_data.csv"
ML_PREDICTIONS_CSV = "ml_predictions.csv"
HEALTH_METRICS_CSV = "health_metrics.csv"

# Initialize CSV files with headers
def initialize_csv_files():
    """Initialize CSV files with headers if they don't exist"""
    # User data CSV
    if not os.path.exists(USER_DATA_CSV):
        with open(USER_DATA_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'timestamp', 'age', 'weight', 'height', 'gender', 'body_fat_percentage',
                'blood_glucose', 'cholesterol', 'liver_fat_cap', 'bmi'
            ])
    
    # ML predictions CSV
    if not os.path.exists(ML_PREDICTIONS_CSV):
        with open(ML_PREDICTIONS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'timestamp', 'user_id', 'predicted_calories', 'predicted_protein',
                'predicted_fat', 'predicted_carbs', 'adherence_score', 'model_confidence'
            ])
    
    # Health metrics CSV
    if not os.path.exists(HEALTH_METRICS_CSV):
        with open(HEALTH_METRICS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'timestamp', 'user_id', 'weight', 'bmi', 'body_fat', 'blood_glucose',
                'cholesterol', 'liver_fat_cap', 'adherence_score'
            ])

app = FastAPI(title="MASLD Diet Recommendation API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class HealthData(BaseModel):
    weight: float
    height: float
    age: int
    gender: str
    body_fat_percentage: float
    blood_glucose: float
    cholesterol: float
    liver_fat_cap: Optional[float] = None

class MealItem(BaseModel):
    name: str
    portion: str
    calories: float
    protein: float
    fat: float
    carbs: float
    fiber: float
    sodium: float

class DailyMeal(BaseModel):
    breakfast: List[MealItem]
    lunch: List[MealItem]
    dinner: List[MealItem]
    snacks: List[MealItem]
    total_daily_calories: float
    total_daily_protein: float
    total_daily_fat: float
    total_daily_carbs: float

class WeeklyRecommendation(BaseModel):
    user_health_summary: Dict[str, Any]
    diet_adherence_score: float
    weekly_meals: List[DailyMeal]
    nutrition_analysis: Dict[str, Any]
    recommendations: List[str]

def generate_synthetic_training_data(n_samples=1000):
    """Generate synthetic training data for ML models"""
    np.random.seed(42)
    
    # Generate synthetic user data
    data = []
    for i in range(n_samples):
        age = np.random.randint(15, 65)
        weight = np.random.uniform(50, 120)
        height = np.random.uniform(150, 190)
        gender = np.random.choice(['male', 'female'])
        body_fat = np.random.uniform(10, 35)
        blood_glucose = np.random.uniform(70, 150)
        cholesterol = np.random.uniform(120, 280)
        liver_fat_cap = np.random.uniform(200, 350)
        
        # Calculate BMI
        bmi = weight / ((height/100) ** 2)
        
        # Generate target variables based on MASLD guidelines
        if gender == 'male':
            base_calories = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            base_calories = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
        
        # Adjust for MASLD (10-15% reduction)
        target_calories = base_calories * 1.2 * 0.85  # Activity factor * MASLD reduction
        target_protein = weight * np.random.uniform(1.0, 1.5)  # 1.0-1.5g per kg
        target_fat = weight * np.random.uniform(0.6, 1.0)     # 0.6-1.0g per kg
        target_carbs = weight * np.random.uniform(2.0, 3.0)   # 2.0-3.0g per kg
        
        # Calculate adherence score based on health parameters
        adherence_score = 100.0
        if bmi > 30:
            adherence_score -= 20
        elif bmi > 25:
            adherence_score -= 10
        if blood_glucose > 126:
            adherence_score -= 25
        elif blood_glucose > 100:
            adherence_score -= 15
        if cholesterol > 240:
            adherence_score -= 20
        elif cholesterol > 200:
            adherence_score -= 10
        if body_fat > 25:
            adherence_score -= 15
        elif body_fat > 20:
            adherence_score -= 10
        if liver_fat_cap > 320:
            adherence_score -= 20
        elif liver_fat_cap > 280:
            adherence_score -= 10
            
        adherence_score = max(0, min(100, adherence_score))
        
        data.append({
            'age': age,
            'weight': weight,
            'height': height,
            'gender': gender,
            'body_fat_percentage': body_fat,
            'blood_glucose': blood_glucose,
            'cholesterol': cholesterol,
            'liver_fat_cap': liver_fat_cap,
            'bmi': bmi,
            'target_calories': target_calories,
            'target_protein': target_protein,
            'target_fat': target_fat,
            'target_carbs': target_carbs,
            'adherence_score': adherence_score
        })
    
    return pd.DataFrame(data)

def train_ml_models():
    """Train ML models for diet recommendation"""
    logger.info("🤖 Training ML models...")
    
    # Generate synthetic training data
    df = generate_synthetic_training_data(2000)
    
    # Prepare features and targets
    feature_columns = ['age', 'weight', 'height', 'body_fat_percentage', 'blood_glucose', 'cholesterol', 'liver_fat_cap', 'bmi']
    target_columns = ['target_calories', 'target_protein', 'target_fat', 'target_carbs', 'adherence_score']
    
    # Encode gender
    le_gender = LabelEncoder()
    df['gender_encoded'] = le_gender.fit_transform(df['gender'])
    feature_columns.append('gender_encoded')
    
    X = df[feature_columns].values
    y = df[target_columns].values
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train models for each target
    models = {
        'calories': RandomForestRegressor(n_estimators=100, random_state=42),
        'protein': GradientBoostingRegressor(n_estimators=100, random_state=42),
        'fat': RandomForestRegressor(n_estimators=100, random_state=42),
        'carbs': GradientBoostingRegressor(n_estimators=100, random_state=42),
        'adherence': LogisticRegression(random_state=42, max_iter=1000)
    }
    
    target_names = ['target_calories', 'target_protein', 'target_fat', 'target_carbs', 'adherence_score']
    
    for i, (target_name, model) in enumerate(models.items()):
        y_target = y_train[:, i]
        
        # For adherence score, treat as classification (0-100 scale)
        if target_name == 'adherence':
            # Convert to classification: 0-40 (poor), 40-70 (fair), 70-100 (good)
            y_target_class = np.digitize(y_target, bins=[40, 70])
            model.fit(X_train_scaled, y_target_class)
            y_pred_class = model.predict(X_test_scaled)
            # Convert back to regression scores for evaluation
            y_pred = np.where(y_pred_class == 0, 30, np.where(y_pred_class == 1, 55, 85))
        else:
            model.fit(X_train_scaled, y_target)
            y_pred = model.predict(X_test_scaled)
        
        # Calculate metrics
        y_test_target = y_test[:, i]
        if target_name != 'adherence':
            mse = mean_squared_error(y_test_target, y_pred)
            r2 = r2_score(y_test_target, y_pred)
            model_metrics[target_name] = {'mse': mse, 'r2': r2}
            logger.info(f"📊 {target_name.title()} Model - R²: {r2:.3f}, MSE: {mse:.2f}")
        else:
            # For adherence, calculate accuracy
            y_test_class = np.digitize(y_test_target, bins=[40, 70])
            accuracy = np.mean(y_pred_class == y_test_class)
            model_metrics[target_name] = {'accuracy': accuracy}
            logger.info(f"📊 {target_name.title()} Model - Accuracy: {accuracy:.3f}")
        
        ml_models[target_name] = model
    
    # Store label encoder
    label_encoders['gender'] = le_gender
    
    logger.info("✅ ML models trained successfully!")

def save_user_data_to_csv(health_data: HealthData, user_id: str):
    """Save user input data to CSV"""
    try:
        bmi = calculate_bmi(health_data.weight, health_data.height)
        timestamp = datetime.now().isoformat()
        
        with open(USER_DATA_CSV, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp, health_data.age, health_data.weight, health_data.height,
                health_data.gender, health_data.body_fat_percentage, health_data.blood_glucose,
                health_data.cholesterol, health_data.liver_fat_cap or 0, bmi
            ])
        
        logger.info(f"💾 User data saved to CSV for user {user_id}")
    except Exception as e:
        logger.error(f"❌ Error saving user data: {str(e)}")

def save_ml_predictions_to_csv(predictions: Dict[str, float], user_id: str, confidence: float = 0.85):
    """Save ML predictions to CSV"""
    try:
        timestamp = datetime.now().isoformat()
        
        with open(ML_PREDICTIONS_CSV, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp, user_id, predictions['calories'], predictions['protein'],
                predictions['fat'], predictions['carbs'], predictions['adherence'], confidence
            ])
        
        logger.info(f"💾 ML predictions saved to CSV for user {user_id}")
    except Exception as e:
        logger.error(f"❌ Error saving ML predictions: {str(e)}")

def save_health_metrics_to_csv(health_data: HealthData, predictions: Dict[str, float], user_id: str):
    """Save health metrics to CSV for dashboard"""
    try:
        bmi = calculate_bmi(health_data.weight, health_data.height)
        timestamp = datetime.now().isoformat()
        
        with open(HEALTH_METRICS_CSV, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp, user_id, health_data.weight, bmi, health_data.body_fat_percentage,
                health_data.blood_glucose, health_data.cholesterol, 
                health_data.liver_fat_cap or 0, predictions['adherence']
            ])
        
        logger.info(f"💾 Health metrics saved to CSV for user {user_id}")
    except Exception as e:
        logger.error(f"❌ Error saving health metrics: {str(e)}")

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Starting MASLD Diet Recommendation API...")
    initialize_csv_files()
    train_ml_models()
    logger.info("📊 Backend server initialized successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 Shutting down MASLD Diet Recommendation API...")

# Pydantic models
class HealthData(BaseModel):
    weight: float
    height: float
    age: int
    gender: str  # "male" or "female"
    body_fat_percentage: float
    blood_glucose: float
    cholesterol: float
    liver_fat_cap: Optional[float] = None
    current_calories: Optional[float] = None
    current_protein: Optional[float] = None
    current_fat: Optional[float] = None
    current_carbs: Optional[float] = None

class MealItem(BaseModel):
    name: str
    portion: str
    calories: float
    protein: float
    fat: float
    carbs: float
    fiber: float
    sodium: float

class DailyMeal(BaseModel):
    breakfast: List[MealItem]
    lunch: List[MealItem]
    dinner: List[MealItem]
    snacks: List[MealItem]
    total_daily_calories: float
    total_daily_protein: float
    total_daily_fat: float
    total_daily_carbs: float

class WeeklyRecommendation(BaseModel):
    user_health_summary: Dict[str, Any]
    diet_adherence_score: float
    weekly_meals: List[DailyMeal]
    nutrition_analysis: Dict[str, Any]
    recommendations: List[str]

# Mock data for MASLD-friendly foods
MASLD_FOODS = {
    "breakfast": [
        {"name": "Bột yến mạch với quả mọng", "portion": "1 bát", "calories": 300, "protein": 12, "fat": 6, "carbs": 45, "fiber": 8, "sodium": 10},
        {"name": "Trứng luộc với bánh mì nguyên cám", "portion": "2 quả trứng + 1 lát", "calories": 280, "protein": 18, "fat": 12, "carbs": 25, "fiber": 4, "sodium": 200},
        {"name": "Sinh tố chuối hạnh nhân", "portion": "1 ly", "calories": 250, "protein": 8, "fat": 10, "carbs": 35, "fiber": 6, "sodium": 15},
        {"name": "Cháo yến mạch với hạt chia", "portion": "1 bát", "calories": 320, "protein": 15, "fat": 8, "carbs": 50, "fiber": 12, "sodium": 20},
    ],
    "lunch": [
        {"name": "Cá hồi nướng với rau xanh", "portion": "150g cá + 200g rau", "calories": 350, "protein": 35, "fat": 15, "carbs": 20, "fiber": 8, "sodium": 300},
        {"name": "Salad gà với quả bơ", "portion": "1 đĩa lớn", "calories": 400, "protein": 30, "fat": 20, "carbs": 25, "fiber": 10, "sodium": 250},
        {"name": "Súp lơ xanh với đậu phụ", "portion": "1 bát", "calories": 280, "protein": 20, "fat": 12, "carbs": 30, "fiber": 8, "sodium": 200},
        {"name": "Cơm gạo lứt với thịt gà", "portion": "1 bát cơm + 100g thịt", "calories": 450, "protein": 35, "fat": 8, "carbs": 55, "fiber": 6, "sodium": 400},
    ],
    "dinner": [
        {"name": "Cá basa hấp với rau củ", "portion": "120g cá + rau củ", "calories": 300, "protein": 25, "fat": 10, "carbs": 25, "fiber": 6, "sodium": 250},
        {"name": "Thịt bò nạc với khoai lang", "portion": "100g thịt + 1 củ khoai", "calories": 380, "protein": 30, "fat": 12, "carbs": 35, "fiber": 5, "sodium": 300},
        {"name": "Rau xào với đậu phụ", "portion": "1 đĩa", "calories": 250, "protein": 15, "fat": 15, "carbs": 20, "fiber": 8, "sodium": 200},
        {"name": "Súp miso với rong biển", "portion": "1 bát", "calories": 180, "protein": 8, "fat": 4, "carbs": 25, "fiber": 4, "sodium": 600},
    ],
    "snacks": [
        {"name": "Hạnh nhân nguyên chất", "portion": "30g", "calories": 170, "protein": 6, "fat": 15, "carbs": 6, "fiber": 3, "sodium": 0},
        {"name": "Táo với bơ hạnh nhân", "portion": "1 quả táo + 1 thìa bơ", "calories": 150, "protein": 4, "fat": 8, "carbs": 20, "fiber": 5, "sodium": 5},
        {"name": "Sữa chua Hy Lạp không đường", "portion": "150g", "calories": 80, "protein": 15, "fat": 0, "carbs": 6, "fiber": 0, "sodium": 50},
        {"name": "Cà rốt với hummus", "portion": "100g cà rốt + 30g hummus", "calories": 120, "protein": 5, "fat": 6, "carbs": 15, "fiber": 5, "sodium": 200},
    ]
}

def calculate_bmi(weight: float, height: float) -> float:
    """Calculate BMI"""
    height_m = height / 100  # Convert cm to m
    return weight / (height_m ** 2)

def predict_nutrition_targets(health_data: HealthData) -> Dict[str, float]:
    """Use ML models to predict nutrition targets"""
    try:
        # Prepare features
        bmi = calculate_bmi(health_data.weight, health_data.height)
        features = np.array([[
            health_data.age,
            health_data.weight,
            health_data.height,
            health_data.body_fat_percentage,
            health_data.blood_glucose,
            health_data.cholesterol,
            health_data.liver_fat_cap or 280,  # Default value if not provided
            bmi
        ]])
        
        # Add gender encoding
        gender_encoded = label_encoders['gender'].transform([health_data.gender])[0]
        features = np.column_stack([features, [gender_encoded]])
        
        # Scale features
        features_scaled = scaler.transform(features)
        
        # Make predictions
        predictions = {}
        for target_name, model in ml_models.items():
            if target_name == 'adherence':
                # For adherence, get class prediction and convert to score
                pred_class = model.predict(features_scaled)[0]
                if pred_class == 0:
                    predictions[target_name] = 35.0  # Poor
                elif pred_class == 1:
                    predictions[target_name] = 60.0  # Fair
                else:
                    predictions[target_name] = 85.0  # Good
            else:
                predictions[target_name] = model.predict(features_scaled)[0]
        
        # Store user data for future retraining
        user_data_history.append({
            'timestamp': datetime.now().isoformat(),
            'features': features[0].tolist(),
            'predictions': predictions
        })
        
        logger.info(f"🧠 ML predictions: {predictions}")
        return predictions
        
    except Exception as e:
        logger.error(f"❌ ML prediction error: {str(e)}")
        # Fallback to rule-based calculation
        return calculate_target_calories_fallback(health_data)

def calculate_target_calories_fallback(health_data: HealthData) -> Dict[str, float]:
    """Fallback calculation when ML models fail"""
    bmi = calculate_bmi(health_data.weight, health_data.height)
    
    # Base metabolic rate calculation
    if health_data.gender.lower() == "male":
        bmr = 88.362 + (13.397 * health_data.weight) + (4.799 * health_data.height) - (5.677 * health_data.age)
    else:
        bmr = 447.593 + (9.247 * health_data.weight) + (3.098 * health_data.height) - (4.330 * health_data.age)
    
    # Activity factor (sedentary for MASLD patients)
    activity_factor = 1.2
    
    # Adjust for weight loss (10-15% calorie reduction for MASLD)
    target_calories = bmr * activity_factor * 0.85
    
    return {
        'calories': round(target_calories),
        'protein': round(health_data.weight * 1.2),
        'fat': round(health_data.weight * 0.8),
        'carbs': round(health_data.weight * 2.5),
        'adherence': 75.0
    }

def generate_daily_meal_plan(health_data: HealthData, ml_predictions: Dict[str, float]) -> DailyMeal:
    """Generate a daily meal plan based on ML predictions"""
    target_calories = ml_predictions['calories']
    
    # Distribute calories across meals
    breakfast_calories = target_calories * 0.25
    lunch_calories = target_calories * 0.35
    dinner_calories = target_calories * 0.30
    snacks_calories = target_calories * 0.10
    
    # Select meals based on MASLD guidelines
    breakfast_items = [MealItem(**random.choice(MASLD_FOODS["breakfast"]))]
    lunch_items = [MealItem(**random.choice(MASLD_FOODS["lunch"]))]
    dinner_items = [MealItem(**random.choice(MASLD_FOODS["dinner"]))]
    snacks_items = [MealItem(**random.choice(MASLD_FOODS["snacks"]))]
    
    # Calculate totals
    total_calories = sum(item.calories for item in breakfast_items + lunch_items + dinner_items + snacks_items)
    total_protein = sum(item.protein for item in breakfast_items + lunch_items + dinner_items + snacks_items)
    total_fat = sum(item.fat for item in breakfast_items + lunch_items + dinner_items + snacks_items)
    total_carbs = sum(item.carbs for item in breakfast_items + lunch_items + dinner_items + snacks_items)
    
    return DailyMeal(
        breakfast=breakfast_items,
        lunch=lunch_items,
        dinner=dinner_items,
        snacks=snacks_items,
        total_daily_calories=total_calories,
        total_daily_protein=total_protein,
        total_daily_fat=total_fat,
        total_daily_carbs=total_carbs
    )

def retrain_models_with_new_data():
    """Retrain models with accumulated user data"""
    if len(user_data_history) < 50:  # Need minimum data for retraining
        return
    
    logger.info("🔄 Retraining models with new user data...")
    
    try:
        # Convert user data to DataFrame
        new_data = []
        for record in user_data_history[-100:]:  # Use last 100 records
            features = record['features']
            predictions = record['predictions']
            
            new_data.append({
                'age': features[0],
                'weight': features[1],
                'height': features[2],
                'body_fat_percentage': features[3],
                'blood_glucose': features[4],
                'cholesterol': features[5],
                'liver_fat_cap': features[6],
                'bmi': features[7],
                'gender_encoded': features[8],
                'target_calories': predictions['calories'],
                'target_protein': predictions['protein'],
                'target_fat': predictions['fat'],
                'target_carbs': predictions['carbs'],
                'adherence_score': predictions['adherence']
            })
        
        # Combine with original synthetic data
        df_original = generate_synthetic_training_data(1000)
        df_new = pd.DataFrame(new_data)
        df_combined = pd.concat([df_original, df_new], ignore_index=True)
        
        # Retrain models
        feature_columns = ['age', 'weight', 'height', 'body_fat_percentage', 'blood_glucose', 'cholesterol', 'liver_fat_cap', 'bmi', 'gender_encoded']
        target_columns = ['target_calories', 'target_protein', 'target_fat', 'target_carbs', 'adherence_score']
        
        X = df_combined[feature_columns].values
        y = df_combined[target_columns].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Retrain each model
        target_names = ['calories', 'protein', 'fat', 'carbs', 'adherence']
        for i, target_name in enumerate(target_names):
            model = ml_models[target_name]
            y_target = y_train[:, i]
            
            if target_name == 'adherence':
                y_target_class = np.digitize(y_target, bins=[40, 70])
                model.fit(X_train_scaled, y_target_class)
            else:
                model.fit(X_train_scaled, y_target)
            
            ml_models[target_name] = model
        
        logger.info("✅ Models retrained successfully with user data!")
        
    except Exception as e:
        logger.error(f"❌ Model retraining failed: {str(e)}")

@app.get("/")
async def root():
    logger.info("📡 Root endpoint accessed")
    return {"message": "MASLD Diet Recommendation API"}

@app.get("/health")
async def health_check():
    logger.info("🏥 Health check endpoint accessed")
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/recommend", response_model=WeeklyRecommendation)
async def get_diet_recommendation(health_data: HealthData):
    """Generate personalized diet recommendation for MASLD patients using ML models"""
    logger.info(f"🧠 AI Recommendation request received for user: {health_data.gender}, age {health_data.age}, weight {health_data.weight}kg")
    try:
        # Generate user ID based on health data
        user_id = f"user_{hash(str(health_data.dict())) % 10000}"
        
        # Use ML models to predict nutrition targets
        ml_predictions = predict_nutrition_targets(health_data)
        
        # Save data to CSV files
        save_user_data_to_csv(health_data, user_id)
        save_ml_predictions_to_csv(ml_predictions, user_id)
        save_health_metrics_to_csv(health_data, ml_predictions, user_id)
        
        # Generate weekly meal plan using ML predictions
        weekly_meals = []
        for _ in range(7):
            daily_meal = generate_daily_meal_plan(health_data, ml_predictions)
            weekly_meals.append(daily_meal)
        
        # Use ML prediction for adherence score
        adherence_score = ml_predictions['adherence']
        
        # Health summary using ML predictions
        health_summary = {
            "bmi": round(calculate_bmi(health_data.weight, health_data.height), 1),
            "target_calories": round(ml_predictions['calories']),
            "target_protein": round(ml_predictions['protein'], 1),
            "target_fat": round(ml_predictions['fat'], 1),
            "target_carbs": round(ml_predictions['carbs'], 1)
        }
        
        # Nutrition analysis
        weekly_avg_calories = sum(meal.total_daily_calories for meal in weekly_meals) / 7
        weekly_avg_protein = sum(meal.total_daily_protein for meal in weekly_meals) / 7
        weekly_avg_fat = sum(meal.total_daily_fat for meal in weekly_meals) / 7
        weekly_avg_carbs = sum(meal.total_daily_carbs for meal in weekly_meals) / 7
        
        nutrition_analysis = {
            "weekly_average_calories": round(weekly_avg_calories, 1),
            "weekly_average_protein": round(weekly_avg_protein, 1),
            "weekly_average_fat": round(weekly_avg_fat, 1),
            "weekly_average_carbs": round(weekly_avg_carbs, 1),
            "calorie_deficit": round(health_summary["target_calories"] - weekly_avg_calories, 1)
        }
        
        # Generate recommendations
        recommendations = []
        if health_data.blood_glucose > 100:
            recommendations.append("Giảm lượng đường và carbohydrate tinh chế")
        if health_data.cholesterol > 200:
            recommendations.append("Tăng cường chất xơ và omega-3, giảm chất béo bão hòa")
        if health_data.body_fat_percentage > 20:
            recommendations.append("Tăng cường hoạt động thể chất và kiểm soát khẩu phần")
        if adherence_score < 70:
            recommendations.append("Tuân thủ nghiêm ngặt chế độ ăn được đề xuất")
        
        recommendations.extend([
            "Uống đủ nước (2-3 lít/ngày)",
            "Ăn đều đặn, tránh bỏ bữa",
            "Hạn chế đồ uống có cồn và đồ ngọt",
            "Tăng cường rau xanh và trái cây"
        ])
        
        logger.info(f"✅ ML-based recommendation generated successfully. Adherence score: {adherence_score:.1f}")
        logger.info(f"📊 Weekly average calories: {nutrition_analysis['weekly_average_calories']:.1f}")
        
        # Retrain models periodically with new data
        if len(user_data_history) % 10 == 0:  # Every 10 requests
            retrain_models_with_new_data()
        
        return WeeklyRecommendation(
            user_health_summary=health_summary,
            diet_adherence_score=adherence_score,
            weekly_meals=weekly_meals,
            nutrition_analysis=nutrition_analysis,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"❌ Error generating recommendation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

def load_csv_data():
    """Load data from CSV files for dashboard"""
    try:
        health_data = []
        ml_predictions = []
        
        # Load health metrics
        if os.path.exists(HEALTH_METRICS_CSV):
            with open(HEALTH_METRICS_CSV, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    health_data.append({
                        'timestamp': row['timestamp'],
                        'weight': float(row['weight']),
                        'bmi': float(row['bmi']),
                        'body_fat': float(row['body_fat']),
                        'blood_glucose': float(row['blood_glucose']),
                        'cholesterol': float(row['cholesterol']),
                        'liver_fat_cap': float(row['liver_fat_cap']),
                        'adherence_score': float(row['adherence_score'])
                    })
        
        # Load ML predictions
        if os.path.exists(ML_PREDICTIONS_CSV):
            with open(ML_PREDICTIONS_CSV, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    ml_predictions.append({
                        'timestamp': row['timestamp'],
                        'calories': float(row['predicted_calories']),
                        'protein': float(row['predicted_protein']),
                        'fat': float(row['predicted_fat']),
                        'carbs': float(row['predicted_carbs']),
                        'adherence': float(row['adherence_score'])
                    })
        
        return health_data, ml_predictions
    except Exception as e:
        logger.error(f"❌ Error loading CSV data: {str(e)}")
        return [], []

@app.get("/api/dashboard-data")
async def get_dashboard_data():
    """Get dashboard data from CSV files with ML analysis"""
    logger.info("📊 Dashboard data request received")
    
    # Load real data from CSV files
    health_data, ml_predictions = load_csv_data()
    
    # If no data available, generate sample data
    if not health_data:
        logger.info("📊 No CSV data found, generating sample data")
        dates = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(29, -1, -1)]
        
        health_metrics = {
            "dates": dates,
            "weight": [round(70 + random.uniform(-2, 2), 1) for _ in range(30)],
            "bmi": [round(24.5 + random.uniform(-1, 1), 1) for _ in range(30)],
            "body_fat": [round(18 + random.uniform(-3, 3), 1) for _ in range(30)],
            "liver_fat_cap": [round(280 + random.uniform(-50, 50), 1) for _ in range(30)]
        }
        
        # Use ML model metrics for nutrition recommendations
        latest_predictions = ml_predictions[-1] if ml_predictions else {
            'calories': 1850, 'protein': 84, 'fat': 56, 'carbs': 175
        }
        
        nutrition_data = {
            "calories": {"consumed": int(latest_predictions['calories'] * 0.9), "recommended": int(latest_predictions['calories'])},
            "protein": {"consumed": int(latest_predictions['protein'] * 0.95), "recommended": int(latest_predictions['protein'])},
            "fat": {"consumed": int(latest_predictions['fat'] * 0.85), "recommended": int(latest_predictions['fat'])},
            "carbs": {"consumed": int(latest_predictions['carbs'] * 0.9), "recommended": int(latest_predictions['carbs'])}
        }
        
        adherence_score = latest_predictions['adherence'] if ml_predictions else 75.5
    else:
        # Use real data from CSV
        logger.info(f"📊 Loading {len(health_data)} records from CSV")
        
        # Generate dates for the last 30 days or available data
        recent_data = health_data[-30:] if len(health_data) >= 30 else health_data
        dates = [data['timestamp'][:10] for data in recent_data]
        
        health_metrics = {
            "dates": dates,
            "weight": [data['weight'] for data in recent_data],
            "bmi": [data['bmi'] for data in recent_data],
            "body_fat": [data['body_fat'] for data in recent_data],
            "liver_fat_cap": [data['liver_fat_cap'] for data in recent_data]
        }
        
        # Use latest ML predictions for nutrition data
        latest_predictions = ml_predictions[-1] if ml_predictions else {
            'calories': 1850, 'protein': 84, 'fat': 56, 'carbs': 175
        }
        
        nutrition_data = {
            "calories": {"consumed": int(latest_predictions['calories'] * 0.9), "recommended": int(latest_predictions['calories'])},
            "protein": {"consumed": int(latest_predictions['protein'] * 0.95), "recommended": int(latest_predictions['protein'])},
            "fat": {"consumed": int(latest_predictions['fat'] * 0.85), "recommended": int(latest_predictions['fat'])},
            "carbs": {"consumed": int(latest_predictions['carbs'] * 0.9), "recommended": int(latest_predictions['carbs'])}
        }
        
        adherence_score = latest_predictions['adherence'] if ml_predictions else health_data[-1]['adherence_score']
    
    # Food group consumption (based on ML analysis)
    food_groups = [
        {"name": "Rau củ", "value": 35, "color": "#22c55e"},
        {"name": "Trái cây", "value": 25, "color": "#f97316"},
        {"name": "Ngũ cốc nguyên hạt", "value": 20, "color": "#eab308"},
        {"name": "Protein nạc", "value": 15, "color": "#3b82f6"},
        {"name": "Đồ ăn nhanh", "value": 5, "color": "#ef4444"}
    ]
    
    logger.info(f"✅ Dashboard data loaded successfully. Adherence score: {adherence_score:.1f}")
    logger.info(f"📊 Data points: {len(health_data)} health records, {len(ml_predictions)} ML predictions")
    
    return {
        "health_metrics": health_metrics,
        "nutrition_data": nutrition_data,
        "food_groups": food_groups,
        "adherence_score": round(adherence_score, 1),
        "ml_insights": {
            "total_predictions": len(ml_predictions),
            "latest_prediction": latest_predictions,
            "model_metrics": model_metrics
        }
    }

@app.get("/api/ml-metrics")
async def get_ml_metrics():
    """Get ML model performance metrics"""
    logger.info("📊 ML metrics request received")
    health_data, ml_predictions = load_csv_data()
    return {
        "model_metrics": model_metrics,
        "user_data_count": len(user_data_history),
        "models_trained": list(ml_models.keys()),
        "csv_data": {
            "health_records": len(health_data),
            "ml_predictions": len(ml_predictions),
            "latest_prediction": ml_predictions[-1] if ml_predictions else None
        }
    }

@app.get("/api/csv-data")
async def get_csv_data():
    """Get raw CSV data for analysis"""
    logger.info("📊 CSV data request received")
    health_data, ml_predictions = load_csv_data()
    return {
        "health_data": health_data,
        "ml_predictions": ml_predictions,
        "summary": {
            "total_health_records": len(health_data),
            "total_predictions": len(ml_predictions),
            "date_range": {
                "earliest": health_data[0]['timestamp'] if health_data else None,
                "latest": health_data[-1]['timestamp'] if health_data else None
            }
        }
    }

@app.post("/api/retrain-models")
async def retrain_models_endpoint():
    """Manually trigger model retraining"""
    logger.info("🔄 Manual model retraining requested")
    try:
        retrain_models_with_new_data()
        return {"message": "Models retrained successfully", "user_data_count": len(user_data_history)}
    except Exception as e:
        logger.error(f"❌ Manual retraining failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    logger.info("🚀 Starting MASLD Diet Recommendation Backend Server...")
    logger.info("📡 Server will be available at: http://localhost:8000")
    logger.info("📖 API Documentation at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

