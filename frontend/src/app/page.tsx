"use client";

import { useState, useEffect } from "react";
import logger from "@/lib/logger";
import Dashboard from "@/components/Dashboard";
import DietRecommendation from "@/components/DietRecommendation";
import { Heart, Utensils } from "lucide-react";

export default function Home() {
  const [activeTab, setActiveTab] = useState<"dashboard" | "recommendation">("dashboard");

  useEffect(() => {
    logger.info("App", "MASLD Diet Recommendation System initialized");
    logger.info("App", `Active tab: ${activeTab}`);
  }, [activeTab]);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <Heart className="h-8 w-8 text-green-600" />
              <h1 className="text-xl font-bold text-gray-900">
                MASLD Diet System
              </h1>
            </div>
            <nav className="flex space-x-8">
              <button
                onClick={() => {
                  logger.info("Navigation", "Switching to Dashboard tab");
                  setActiveTab("dashboard");
                }}
                className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === "dashboard"
                    ? "bg-green-100 text-green-700"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                <Heart className="h-4 w-4" />
                <span>Dashboard</span>
              </button>
              <button
                onClick={() => {
                  logger.info("Navigation", "Switching to AI Recommendation tab");
                  setActiveTab("recommendation");
                }}
                className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === "recommendation"
                    ? "bg-green-100 text-green-700"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                <Utensils className="h-4 w-4" />
                <span>AI Recommendation</span>
              </button>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === "dashboard" ? <Dashboard /> : <DietRecommendation />}
      </main>
    </div>
  );
}