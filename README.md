# MASLD Diet Recommendation System

Ứng dụng AI gợi ý chế độ ăn cho thanh thiếu niên mắc MASLD (Metabolic dysfunction-associated steatotic liver disease) với giao diện web hiện đại và machine learning backend.

## 🚀 Tính năng chính

### Frontend (Next.js + TailwindCSS + Recharts)
- **Dashboard trực quan**: Biểu đồ theo dõi chỉ số sức khỏe theo thời gian
- **AI Recommendation**: Giao diện nhập thông tin và nhận thực đơn gợi ý
- **Charts đa dạng**: Line Chart, Bar Chart, Pie Chart, Gauge Chart
- **Responsive design**: Hoạt động tốt trên mọi thiết bị

### Backend (Python FastAPI + ML)
- **Machine Learning**: Random Forest, Gradient Boosting cho phân tích
- **API RESTful**: Endpoints cho dashboard data và diet recommendation
- **MASLD-specific**: Tối ưu cho bệnh nhân gan nhiễm mỡ không do rượu
- **Nutritional Analysis**: Tính toán chính xác dinh dưỡng và khuyến nghị

## 🛠️ Công nghệ sử dụng

### Frontend
- **Next.js 14**: React framework với App Router
- **TypeScript**: Type safety và better development experience
- **TailwindCSS**: Utility-first CSS framework
- **Recharts**: React charting library
- **Lucide React**: Modern icon library

### Backend
- **FastAPI**: Modern Python web framework
- **Scikit-learn**: Machine learning library
- **Pandas & NumPy**: Data processing
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server

## 📦 Cài đặt và chạy

### Yêu cầu hệ thống
- Node.js 18+ 
- Python 3.8+
- npm hoặc yarn

### 1. Clone repository
```bash
git clone <repository-url>
cd diet-recommendation-system
```

### 2. Setup Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Backend sẽ chạy tại: `http://localhost:8000`

### 3. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend sẽ chạy tại: `http://localhost:3000`

### 4. Kiểm tra API

Backend cung cấp các endpoints:
- `GET /` - Health check
- `GET /api/dashboard-data` - Mock data cho dashboard
- `POST /api/recommend` - AI diet recommendation

## 🎯 Cách sử dụng

### Dashboard
1. Truy cập `http://localhost:3000`
2. Chọn tab "Dashboard" để xem:
   - Biểu đồ thay đổi chỉ số sức khỏe (Cân nặng, BMI, % mỡ cơ thể, mỡ gan)
   - Tình trạng dinh dưỡng so với khuyến nghị
   - Phân bố nhóm thực phẩm tiêu thụ
   - Chỉ số tuân thủ chế độ ăn

### AI Recommendation
1. Chọn tab "AI Recommendation"
2. Nhập thông tin sức khỏe:
   - Cân nặng, chiều cao, tuổi, giới tính
   - % mỡ cơ thể, đường huyết, cholesterol
   - Chỉ số mỡ gan (tùy chọn)
3. Nhấn "Nhận Thực Đơn Gợi ý"
4. Xem kết quả:
   - Tóm tắt sức khỏe và mục tiêu dinh dưỡng
   - Thực đơn 7 ngày với chi tiết từng bữa ăn
   - Khuyến nghị cải thiện sức khỏe

## 🧠 Machine Learning Model

### Thuật toán sử dụng
- **Random Forest Regressor**: Dự đoán nhu cầu dinh dưỡng
- **Standard Scaler**: Chuẩn hóa dữ liệu đầu vào
- **MASLD Guidelines**: Tối ưu cho bệnh nhân gan nhiễm mỡ

### Input Features
- Thông tin cơ bản: cân nặng, chiều cao, tuổi, giới tính
- Chỉ số sức khỏe: % mỡ cơ thể, đường huyết, cholesterol, mỡ gan
- Tình trạng hiện tại: lượng calo, protein, chất béo, carb nạp vào

### Output
- Thực đơn 7 ngày với từng bữa ăn chi tiết
- Phân tích dinh dưỡng và khuyến nghị cải thiện
- Điểm số tuân thủ chế độ ăn

## 📊 Dữ liệu mẫu

### Dashboard Data
- 30 ngày dữ liệu chỉ số sức khỏe giả lập
- Tình trạng dinh dưỡng hiện tại
- Phân bố nhóm thực phẩm
- Điểm tuân thủ chế độ ăn

### Food Database
- **Breakfast**: Bột yến mạch, trứng, sinh tố, cháo
- **Lunch**: Cá hồi, salad gà, súp lơ, cơm gạo lứt
- **Dinner**: Cá basa, thịt bò nạc, rau xào, súp miso
- **Snacks**: Hạnh nhân, táo, sữa chua, cà rốt

## 🎨 Giao diện

### Design System
- **Colors**: Green primary, blue secondary, orange accent
- **Typography**: Inter font family
- **Components**: Card-based layout với shadows
- **Charts**: Responsive với tooltips và legends

### Responsive Breakpoints
- Mobile: < 768px
- Tablet: 768px - 1024px  
- Desktop: > 1024px

## 🔧 Development

### Project Structure
```
diet-recommendation-system/
├── backend/
│   ├── app.py              # FastAPI main application
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx  # Root layout
│   │   │   └── page.tsx    # Main page with tabs
│   │   └── components/
│   │       ├── Dashboard.tsx           # Dashboard component
│   │       └── DietRecommendation.tsx  # AI recommendation component
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.js  # TailwindCSS configuration
└── README.md
```

### Scripts
```bash
# Backend
python app.py                    # Run FastAPI server
pip install -r requirements.txt  # Install Python dependencies

# Frontend  
npm run dev                     # Run Next.js development server
npm run build                   # Build for production
npm run start                   # Start production server
```

## 🚀 Deployment

### Backend (FastAPI)
```bash
# Production with Gunicorn
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend (Next.js)
```bash
# Build and start production
npm run build
npm run start
```

## 📝 API Documentation

### Endpoints

#### `GET /api/dashboard-data`
Trả về dữ liệu mock cho dashboard.

**Response:**
```json
{
  "health_metrics": {
    "dates": ["2024-01-01", ...],
    "weight": [70.0, ...],
    "bmi": [24.2, ...],
    "body_fat": [18.5, ...],
    "liver_fat_cap": [280.0, ...]
  },
  "nutrition_data": {
    "calories": {"consumed": 1800, "recommended": 2000},
    "protein": {"consumed": 85, "recommended": 90},
    "fat": {"consumed": 65, "recommended": 70},
    "carbs": {"consumed": 180, "recommended": 200}
  },
  "food_groups": [...],
  "adherence_score": 75.5
}
```

#### `POST /api/recommend`
Tạo thực đơn gợi ý dựa trên thông tin sức khỏe.

**Request:**
```json
{
  "weight": 70.0,
  "height": 170.0,
  "age": 25,
  "gender": "male",
  "body_fat_percentage": 20.0,
  "blood_glucose": 90.0,
  "cholesterol": 180.0,
  "liver_fat_cap": 280.0
}
```

**Response:**
```json
{
  "user_health_summary": {
    "bmi": 24.2,
    "target_calories": 1850,
    "target_protein": 84.0,
    "target_fat": 56.0,
    "target_carbs": 175.0
  },
  "diet_adherence_score": 78.5,
  "weekly_meals": [...],
  "nutrition_analysis": {...},
  "recommendations": [...]
}
```

## 🤝 Contributing

1. Fork repository
2. Tạo feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

## 📞 Contact

- **Author**: [Phạm Văn Hùng]
- **Email**: [phamhung412004@gmail.com]
- **Project Link**: [https://github.com/yourusername/diet-recommendation-system](https://github.com/yourusername/diet-recommendation-system)

## 🙏 Acknowledgments

- FastAPI documentation và community
- Next.js team và React ecosystem
- Recharts library cho charting
- TailwindCSS cho styling
- Scikit-learn cho machine learning
- MASLD clinical guidelines và research papers