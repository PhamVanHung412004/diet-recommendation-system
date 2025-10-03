"use client";

import { useState } from "react";
import logger from "@/lib/logger";
import { 
  User, 
  Weight, 
  Ruler, 
  Calendar, 
  Heart, 
  Activity,
  Droplets,
  TrendingUp,
  Utensils,
  Clock,
  Target
} from "lucide-react";

interface HealthData {
  weight: number;
  height: number;
  age: number;
  gender: string;
  body_fat_percentage: number;
  blood_glucose: number;
  cholesterol: number;
  liver_fat_cap?: number;
  current_calories?: number;
  current_protein?: number;
  current_fat?: number;
  current_carbs?: number;
}

interface MealItem {
  name: string;
  portion: string;
  calories: number;
  protein: number;
  fat: number;
  carbs: number;
  fiber: number;
  sodium: number;
}

interface DailyMeal {
  breakfast: MealItem[];
  lunch: MealItem[];
  dinner: MealItem[];
  snacks: MealItem[];
  total_daily_calories: number;
  total_daily_protein: number;
  total_daily_fat: number;
  total_daily_carbs: number;
}

interface Recommendation {
  user_health_summary: {
    bmi: number;
    target_calories: number;
    target_protein: number;
    target_fat: number;
    target_carbs: number;
  };
  diet_adherence_score: number;
  weekly_meals: DailyMeal[];
  nutrition_analysis: {
    weekly_average_calories: number;
    weekly_average_protein: number;
    weekly_average_fat: number;
    weekly_average_carbs: number;
    calorie_deficit: number;
  };
  recommendations: string[];
}

export default function DietRecommendation() {
  const [healthData, setHealthData] = useState<HealthData>({
    weight: 70,
    height: 170,
    age: 25,
    gender: "male",
    body_fat_percentage: 20,
    blood_glucose: 90,
    cholesterol: 180,
    liver_fat_cap: 280,
    current_calories: 2000,
    current_protein: 90,
    current_fat: 70,
    current_carbs: 200,
  });

  const [recommendation, setRecommendation] = useState<Recommendation | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedDay, setSelectedDay] = useState(0);

  const handleInputChange = (field: keyof HealthData, value: string | number) => {
    setHealthData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    logger.info("Recommendation", "Submitting health data for AI analysis", healthData);
    
    try {
      const response = await fetch("http://localhost:8000/api/recommend", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(healthData),
      });

      if (!response.ok) {
        throw new Error("Failed to fetch recommendation");
      }

      const result = await response.json();
      setRecommendation(result);
      logger.info("Recommendation", "AI recommendation received successfully", {
        adherenceScore: result.diet_adherence_score,
        weeklyMealsCount: result.weekly_meals.length,
        recommendationsCount: result.recommendations.length
      });
    } catch (error) {
      logger.error("Recommendation", "Failed to fetch AI recommendation", error);
      // Mock data as fallback
      setRecommendation({
        user_health_summary: {
          bmi: 24.2,
          target_calories: 1850,
          target_protein: 84,
          target_fat: 56,
          target_carbs: 175,
        },
        diet_adherence_score: 78.5,
        weekly_meals: Array.from({ length: 7 }, (_, i) => ({
          breakfast: [{
            name: "Bột yến mạch với quả mọng",
            portion: "1 bát",
            calories: 300,
            protein: 12,
            fat: 6,
            carbs: 45,
            fiber: 8,
            sodium: 10,
          }],
          lunch: [{
            name: "Cá hồi nướng với rau xanh",
            portion: "150g cá + 200g rau",
            calories: 350,
            protein: 35,
            fat: 15,
            carbs: 20,
            fiber: 8,
            sodium: 300,
          }],
          dinner: [{
            name: "Cá basa hấp với rau củ",
            portion: "120g cá + rau củ",
            calories: 300,
            protein: 25,
            fat: 10,
            carbs: 25,
            fiber: 6,
            sodium: 250,
          }],
          snacks: [{
            name: "Hạnh nhân nguyên chất",
            portion: "30g",
            calories: 170,
            protein: 6,
            fat: 15,
            carbs: 6,
            fiber: 3,
            sodium: 0,
          }],
          total_daily_calories: 1120,
          total_daily_protein: 78,
          total_daily_fat: 46,
          total_daily_carbs: 96,
        })),
        nutrition_analysis: {
          weekly_average_calories: 1120,
          weekly_average_protein: 78,
          weekly_average_fat: 46,
          weekly_average_carbs: 96,
          calorie_deficit: 730,
        },
        recommendations: [
          "Giảm lượng đường và carbohydrate tinh chế",
          "Tăng cường chất xơ và omega-3",
          "Hạn chế đồ uống có cồn và đồ ngọt",
          "Uống đủ nước (2-3 lít/ngày)",
        ],
      });
    } finally {
      setLoading(false);
    }
  };

  const getMealIcon = (mealType: string) => {
    switch (mealType) {
      case "breakfast":
        return "🌅";
      case "lunch":
        return "☀️";
      case "dinner":
        return "🌙";
      case "snacks":
        return "🍎";
      default:
        return "🍽️";
    }
  };

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          AI Personalized Diet Recommendation
        </h1>
        <p className="text-gray-600">
          Nhập thông tin sức khỏe để nhận thực đơn gợi ý phù hợp cho bệnh nhân MASLD
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Health Data Form */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center">
            <User className="h-6 w-6 mr-2 text-blue-600" />
            Thông Tin Sức Khỏe
          </h2>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Basic Info Row */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Weight className="inline h-4 w-4 mr-1" />
                  Cân nặng (kg)
                </label>
                <input
                  type="number"
                  value={healthData.weight}
                  onChange={(e) => handleInputChange("weight", parseFloat(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                  step="0.1"
                  min="30"
                  max="200"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Ruler className="inline h-4 w-4 mr-1" />
                  Chiều cao (cm)
                </label>
                <input
                  type="number"
                  value={healthData.height}
                  onChange={(e) => handleInputChange("height", parseFloat(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                  min="100"
                  max="250"
                />
              </div>
            </div>

            {/* Age and Gender Row */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <Calendar className="inline h-4 w-4 mr-1" />
                  Tuổi
                </label>
                <input
                  type="number"
                  value={healthData.age}
                  onChange={(e) => handleInputChange("age", parseInt(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                  min="10"
                  max="100"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  <User className="inline h-4 w-4 mr-1" />
                  Giới tính
                </label>
                <select
                  value={healthData.gender}
                  onChange={(e) => handleInputChange("gender", e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                >
                  <option value="male">Nam</option>
                  <option value="female">Nữ</option>
                </select>
              </div>
            </div>

            {/* Health Metrics */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                <Activity className="inline h-4 w-4 mr-1" />
                % Mỡ cơ thể
              </label>
              <input
                type="number"
                value={healthData.body_fat_percentage}
                onChange={(e) => handleInputChange("body_fat_percentage", parseFloat(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                step="0.1"
                min="5"
                max="50"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                <Droplets className="inline h-4 w-4 mr-1" />
                Đường huyết (mg/dL)
              </label>
              <input
                type="number"
                value={healthData.blood_glucose}
                onChange={(e) => handleInputChange("blood_glucose", parseFloat(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                min="50"
                max="300"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                <TrendingUp className="inline h-4 w-4 mr-1" />
                Cholesterol (mg/dL)
              </label>
              <input
                type="number"
                value={healthData.cholesterol}
                onChange={(e) => handleInputChange("cholesterol", parseFloat(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                min="100"
                max="400"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                <Heart className="inline h-4 w-4 mr-1" />
                Chỉ số mỡ gan (CAP)
              </label>
              <input
                type="number"
                value={healthData.liver_fat_cap || ""}
                onChange={(e) => handleInputChange("liver_fat_cap", parseFloat(e.target.value) || undefined)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-900 font-medium"
                min="100"
                max="400"
                placeholder="Tùy chọn"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="flex items-center justify-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Đang phân tích...
                </div>
              ) : (
                "Nhận Thực Đơn Gợi Ý"
              )}
            </button>
          </form>
        </div>

        {/* Health Summary */}
        {recommendation && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center">
              <Target className="h-6 w-6 mr-2 text-green-600" />
              Tóm Tắt Sức Khỏe
            </h2>
            
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="text-sm text-blue-600 font-medium">BMI</div>
                  <div className="text-2xl font-bold text-blue-900">{recommendation.user_health_summary.bmi}</div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="text-sm text-green-600 font-medium">Điểm tuân thủ</div>
                  <div className="text-2xl font-bold text-green-900">{recommendation.diet_adherence_score.toFixed(1)}/100</div>
                </div>
              </div>
              
              <div className="bg-gray-50 p-4 rounded-lg">
                <h3 className="font-medium text-gray-900 mb-2">Mục tiêu dinh dưỡng hàng ngày</h3>
                <div className="grid grid-cols-2 gap-2 text-sm text-gray-900 font-medium">
                  <div>Calories: {recommendation.user_health_summary.target_calories} kcal</div>
                  <div>Protein: {recommendation.user_health_summary.target_protein} g</div>
                  <div>Chất béo: {recommendation.user_health_summary.target_fat} g</div>
                  <div>Carb: {recommendation.user_health_summary.target_carbs} g</div>
                </div>
              </div>

              <div className="bg-yellow-50 p-4 rounded-lg">
                <h3 className="font-medium text-gray-900 mb-2">Khuyến nghị</h3>
                <ul className="text-sm text-gray-800 font-medium space-y-1">
                  {recommendation.recommendations.slice(0, 3).map((rec, index) => (
                    <li key={index} className="flex items-start">
                      <span className="text-yellow-600 mr-2">•</span>
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Weekly Meal Plan */}
      {recommendation && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center">
            <Utensils className="h-6 w-6 mr-2 text-orange-600" />
            Thực Đơn Tuần
          </h2>
          
          {/* Day Selector */}
          <div className="flex space-x-2 mb-6 overflow-x-auto">
            {recommendation.weekly_meals.map((_, index) => (
              <button
                key={index}
                onClick={() => setSelectedDay(index)}
                className={`px-4 py-2 rounded-md text-sm font-medium whitespace-nowrap ${
                  selectedDay === index
                    ? "bg-green-600 text-white"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                Ngày {index + 1}
              </button>
            ))}
          </div>

          {/* Selected Day Meal Plan */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {Object.entries(recommendation.weekly_meals[selectedDay]).map(([mealType, items]) => {
              if (typeof items === 'number') return null; // Skip totals
              
              return (
                <div key={mealType} className="bg-gray-50 rounded-lg p-4">
                  <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
                    <span className="text-lg mr-2">{getMealIcon(mealType)}</span>
                    {mealType === 'breakfast' ? 'Sáng' :
                     mealType === 'lunch' ? 'Trưa' :
                     mealType === 'dinner' ? 'Tối' : 'Ăn nhẹ'}
                  </h3>
                  
                  <div className="space-y-3">
                    {items.map((item, index) => (
                      <div key={index} className="bg-white p-3 rounded border">
                        <div className="font-medium text-gray-900 text-sm">{item.name}</div>
                        <div className="text-xs text-gray-700 mb-2">{item.portion}</div>
                        <div className="grid grid-cols-2 gap-1 text-xs text-gray-900 font-medium">
                          <div>Cal: {item.calories}</div>
                          <div>Protein: {item.protein}g</div>
                          <div>Fat: {item.fat}g</div>
                          <div>Carb: {item.carbs}g</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Daily Totals */}
          <div className="mt-6 bg-green-50 p-4 rounded-lg">
            <h3 className="font-semibold text-gray-900 mb-2">Tổng dinh dưỡng ngày {selectedDay + 1}</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div className="text-center">
                <div className="font-medium text-green-700">Calories</div>
                <div className="text-lg font-bold text-gray-900">
                  {recommendation.weekly_meals[selectedDay].total_daily_calories}
                </div>
              </div>
              <div className="text-center">
                <div className="font-medium text-green-700">Protein</div>
                <div className="text-lg font-bold text-gray-900">
                  {recommendation.weekly_meals[selectedDay].total_daily_protein}g
                </div>
              </div>
              <div className="text-center">
                <div className="font-medium text-green-700">Chất béo</div>
                <div className="text-lg font-bold text-gray-900">
                  {recommendation.weekly_meals[selectedDay].total_daily_fat}g
                </div>
              </div>
              <div className="text-center">
                <div className="font-medium text-green-700">Carb</div>
                <div className="text-lg font-bold text-gray-900">
                  {recommendation.weekly_meals[selectedDay].total_daily_carbs}g
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

