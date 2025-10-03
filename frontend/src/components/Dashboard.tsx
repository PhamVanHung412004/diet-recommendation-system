"use client";

import { useState, useEffect } from "react";
import logger from "@/lib/logger";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { Activity, Target, PieChart as PieChartIcon, Gauge } from "lucide-react";

interface DashboardData {
  health_metrics: {
    dates: string[];
    weight: number[];
    bmi: number[];
    body_fat: number[];
    liver_fat_cap: number[];
  };
  nutrition_data: {
    calories: { consumed: number; recommended: number };
    protein: { consumed: number; recommended: number };
    fat: { consumed: number; recommended: number };
    carbs: { consumed: number; recommended: number };
  };
  food_groups: {
    name: string;
    value: number;
    color: string;
  }[];
  adherence_score: number;
}

const COLORS = ["#22c55e", "#f97316", "#eab308", "#3b82f6", "#ef4444"];

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      logger.info("Dashboard", "Loading dashboard data...");
      try {
        const response = await fetch("http://localhost:8000/api/dashboard-data");
        const result = await response.json();
        setData(result);
        logger.info("Dashboard", "Dashboard data loaded successfully", { 
          healthMetricsCount: result.health_metrics.dates.length,
          adherenceScore: result.adherence_score 
        });
      } catch (error) {
        logger.error("Dashboard", "Failed to fetch dashboard data", error);
        // Use mock data as fallback
        setData({
          health_metrics: {
            dates: Array.from({ length: 30 }, (_, i) => {
              const date = new Date();
              date.setDate(date.getDate() - 29 + i);
              return date.toISOString().split('T')[0];
            }),
            weight: Array.from({ length: 30 }, () => 70 + Math.random() * 4),
            bmi: Array.from({ length: 30 }, () => 24 + Math.random() * 2),
            body_fat: Array.from({ length: 30 }, () => 18 + Math.random() * 6),
            liver_fat_cap: Array.from({ length: 30 }, () => 280 + Math.random() * 100),
          },
          nutrition_data: {
            calories: { consumed: 1800, recommended: 2000 },
            protein: { consumed: 85, recommended: 90 },
            fat: { consumed: 65, recommended: 70 },
            carbs: { consumed: 180, recommended: 200 },
          },
          food_groups: [
            { name: "Rau củ", value: 35, color: "#22c55e" },
            { name: "Trái cây", value: 25, color: "#f97316" },
            { name: "Ngũ cốc nguyên hạt", value: 20, color: "#eab308" },
            { name: "Protein nạc", value: 15, color: "#3b82f6" },
            { name: "Đồ ăn nhanh", value: 5, color: "#ef4444" },
          ],
          adherence_score: 75 + Math.random() * 20,
        });
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center text-gray-500">
        Không thể tải dữ liệu dashboard
      </div>
    );
  }

  // Prepare line chart data
  const lineChartData = data.health_metrics.dates.map((date, index) => ({
    date: new Date(date).toLocaleDateString('vi-VN', { month: 'short', day: 'numeric' }),
    weight: data.health_metrics.weight[index],
    bmi: data.health_metrics.bmi[index],
    bodyFat: data.health_metrics.body_fat[index],
    liverFat: data.health_metrics.liver_fat_cap[index],
  }));

  // Prepare nutrition bar chart data
  const nutritionData = [
    {
      name: "Calories",
      consumed: data.nutrition_data.calories.consumed,
      recommended: data.nutrition_data.calories.recommended,
    },
    {
      name: "Protein (g)",
      consumed: data.nutrition_data.protein.consumed,
      recommended: data.nutrition_data.protein.recommended,
    },
    {
      name: "Chất béo (g)",
      consumed: data.nutrition_data.fat.consumed,
      recommended: data.nutrition_data.fat.recommended,
    },
    {
      name: "Carb (g)",
      consumed: data.nutrition_data.carbs.consumed,
      recommended: data.nutrition_data.carbs.recommended,
    },
  ];

  // Gauge component
  const GaugeChart = ({ value, max = 100 }: { value: number; max?: number }) => {
    const percentage = (value / max) * 100;
    const strokeColor = percentage >= 80 ? "#22c55e" : percentage >= 60 ? "#eab308" : "#ef4444";
    
    return (
      <div className="relative w-48 h-48 mx-auto">
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
          <circle
            cx="50"
            cy="50"
            r="40"
            stroke="#e5e7eb"
            strokeWidth="8"
            fill="none"
          />
          <circle
            cx="50"
            cy="50"
            r="40"
            stroke={strokeColor}
            strokeWidth="8"
            fill="none"
            strokeDasharray={`${percentage * 2.51} 251`}
            strokeLinecap="round"
            className="transition-all duration-500"
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">{value.toFixed(1)}</div>
            <div className="text-sm text-gray-500">/ 100</div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Dashboard Tình Trạng Sức Khỏe & Dinh Dưỡng
        </h1>
        <p className="text-gray-600">
          Theo dõi các chỉ số sức khỏe và dinh dưỡng cho bệnh nhân MASLD
        </p>
      </div>

      {/* Health Metrics Line Chart */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center space-x-2 mb-6">
          <Activity className="h-6 w-6 text-blue-600" />
          <h2 className="text-xl font-semibold text-gray-900">
            Biểu Đồ Thay Đổi Chỉ Số Sức Khỏe
          </h2>
        </div>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={lineChartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="date" 
                tick={{ fontSize: 12 }}
                interval="preserveStartEnd"
              />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="weight" 
                stroke="#22c55e" 
                strokeWidth={2}
                name="Cân nặng (kg)"
              />
              <Line 
                type="monotone" 
                dataKey="bmi" 
                stroke="#3b82f6" 
                strokeWidth={2}
                name="BMI"
              />
              <Line 
                type="monotone" 
                dataKey="bodyFat" 
                stroke="#f97316" 
                strokeWidth={2}
                name="% Mỡ cơ thể"
              />
              <Line 
                type="monotone" 
                dataKey="liverFat" 
                stroke="#ef4444" 
                strokeWidth={2}
                name="Chỉ số mỡ gan"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Nutrition and Food Groups Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Nutrition Bar Chart */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center space-x-2 mb-6">
            <Target className="h-6 w-6 text-green-600" />
            <h2 className="text-xl font-semibold text-gray-900">
              Tình Trạng Dinh Dưỡng Hàng Ngày
            </h2>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={nutritionData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="consumed" fill="#22c55e" name="Đã nạp" />
                <Bar dataKey="recommended" fill="#e5e7eb" name="Khuyến nghị" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Food Groups Pie Chart */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center space-x-2 mb-6">
            <PieChartIcon className="h-6 w-6 text-orange-600" />
            <h2 className="text-xl font-semibold text-gray-900">
              Nhóm Thực Phẩm Tiêu Thụ
            </h2>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.food_groups}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {data.food_groups.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Diet Adherence Score */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center space-x-2 mb-6">
          <Gauge className="h-6 w-6 text-purple-600" />
          <h2 className="text-xl font-semibold text-gray-900">
            Chỉ Số Tuân Thủ Chế Độ Ăn
          </h2>
        </div>
        <div className="flex flex-col items-center">
          <GaugeChart value={data.adherence_score} />
          <div className="mt-4 text-center">
            <div className="text-lg font-semibold text-gray-900">
              {data.adherence_score >= 80 
                ? "Xuất sắc" 
                : data.adherence_score >= 60 
                ? "Tốt" 
                : "Cần cải thiện"
              }
            </div>
            <p className="text-sm text-gray-500 mt-1">
              Điểm số: {data.adherence_score.toFixed(1)}/100
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

