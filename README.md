# Driving Lessons Mobile App

A comprehensive end-to-end solution for driving students to log lessons, track mistakes, visualize routes, and receive AI-powered insights with readiness scoring.

## Features

- **User Authentication**: Secure signup/login with JWT tokens
- **Lesson Management**: Create, track, and manage driving lessons
- **Mistake Tracking**: Log driving mistakes with categories and severity levels
- **GPS Route Tracking**: Record routes with real-time speed monitoring
- **Map Visualization**: View routes with highway/city segment classification
- **AI Insights**: Google Gemini-powered performance analysis
- **Readiness Scoring**: Algorithm-based exam readiness calculation
- **Weekly Notifications**: Focused practice reminders based on insights

## Tech Stack

### Backend
- **Framework**: Python FastAPI
- **Database**: PostgreSQL (Supabase)
- **Authentication**: JWT with BCrypt password hashing
- **AI**: Google Gemini API
- **ORM**: SQLAlchemy (async)

### Mobile
- **Framework**: Flutter (Dart)
- **State Management**: Provider
- **Navigation**: GoRouter
- **Maps**: Google Maps Flutter
- **Location**: Geolocator

## Project Structure

```
Ritesh_Prakash/
├── backend/                # FastAPI Backend
│   ├── app/
│   │   ├── main.py         # Application entry point
│   │   ├── config.py       # Configuration management
│   │   ├── database.py     # Database connection
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic validation schemas
│   │   ├── routers/        # API route handlers
│   │   ├── services/       # Business logic layer
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── .env.example
│
├── mobile/                 # Flutter App
│   ├── lib/
│   │   ├── main.dart       # App entry point
│   │   ├── config/         # App configuration
│   │   ├── models/         # Data models
│   │   ├── providers/      # State management
│   │   ├── services/       # API & device services
│   │   ├── screens/        # UI screens
│   │   └── widgets/        # Reusable components
│   └── pubspec.yaml
│
├── docs/                   # Documentation
├── scripts/                # Setup scripts
└── postman/                # API collection
```

## Getting Started

### Prerequisites

- Python 3.10+
- Flutter 3.16+
- PostgreSQL database (or Supabase account)
- Google Cloud account (for Maps API)
- Google AI Studio account (for Gemini API)

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Run the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Access API documentation**:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Mobile Setup

1. **Navigate to mobile directory**:
   ```bash
   cd mobile
   ```

2. **Install dependencies**:
   ```bash
   flutter pub get
   ```

3. **Configure API URL**:
   Edit `lib/config/constants.dart`:
   ```dart
   static const String baseUrl = 'http://YOUR_BACKEND_URL:8000';
   ```

4. **Add Google Maps API key**:

   **Android** (`android/app/src/main/AndroidManifest.xml`):
   ```xml
   <meta-data
       android:name="com.google.android.geo.API_KEY"
       android:value="YOUR_GOOGLE_MAPS_API_KEY"/>
   ```

   **iOS** (`ios/Runner/AppDelegate.swift`):
   ```swift
   GMSServices.provideAPIKey("YOUR_GOOGLE_MAPS_API_KEY")
   ```

5. **Run the app**:
   ```bash
   flutter run
   ```

## Environment Variables

### Backend (.env)

```env
# Database (Supabase PostgreSQL)
DATABASE_URL=postgresql://user:password@host:5432/database

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# AI (Google Gemini)
GEMINI_API_KEY=your-gemini-api-key

# Environment
ENVIRONMENT=development
DEBUG=true
```

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `POST /api/auth/logout` - Logout user
- `GET /api/me` - Get current user profile

### Lessons
- `POST /api/lessons` - Create new lesson
- `GET /api/lessons` - List user's lessons
- `GET /api/lessons/{id}` - Get lesson details
- `PUT /api/lessons/{id}` - Update lesson
- `POST /api/lessons/{id}/end` - End active lesson
- `DELETE /api/lessons/{id}` - Delete lesson

### Mistakes
- `GET /api/mistakes/categories` - List mistake categories
- `POST /api/lessons/{id}/mistakes` - Add mistake to lesson
- `GET /api/lessons/{id}/mistakes` - List lesson mistakes
- `PUT /api/mistakes/{id}` - Update mistake
- `DELETE /api/mistakes/{id}` - Delete mistake

### Route Points
- `POST /api/lessons/{id}/route-points` - Bulk upload GPS points
- `GET /api/lessons/{id}/route-points` - Get route points
- `GET /api/lessons/{id}/route-points/stats` - Get route statistics
- `GET /api/lessons/{id}/route-points/geojson` - Get route as GeoJSON

### Insights
- `GET /api/users/{id}/readiness` - Get readiness score
- `POST /api/insights/generate` - Generate new insight
- `GET /api/users/{id}/insights` - Get insight history
- `GET /api/insights/weekly` - Get weekly summary

## Readiness Scoring Algorithm

The readiness score (0-100) is calculated using:

```
Score = 100 - SeverityPenalty - CategoryPenalty + TrendBonus

SeverityPenalty = Sum of (mistake severity × weight)
  - Minor (1): -2 points
  - Moderate (2): -4 points
  - Significant (3): -6 points
  - Major (4): -8 points
  - Critical (5): -10 points

CategoryPenalty = (repeated category count - 3) × 5
  Applied when same mistake category occurs 4+ times

TrendBonus = ±5 points
  +5 for 20%+ improvement over recent lessons
  -5 for 20%+ decline
```

## Database Schema

See `docs/database_schema.sql` for the complete schema.

Key tables:
- `users` - User accounts
- `lessons` - Driving lesson sessions
- `mistake_categories` - Reference table for mistake types
- `mistakes` - Individual mistake records
- `route_points` - GPS tracking data
- `insights` - AI-generated insights

## Testing

### Backend Tests
```bash
cd backend
pytest app/tests/ -v
```

### Flutter Tests
```bash
cd mobile
flutter test
```

## Demo

1. Create a demo account or use seeded data
2. Create a new lesson
3. Add some mistakes during the lesson
4. End the lesson
5. Generate insights to see AI analysis
6. View your readiness score

## Credentials Setup

### 1. Supabase (Database)
1. Go to https://supabase.com
2. Create a new project
3. Go to Settings > Database
4. Copy the connection string

### 2. Google Gemini API
1. Go to https://makersuite.google.com/app/apikey
2. Create an API key
3. Add to `.env` as `GEMINI_API_KEY`

### 3. Google Maps API
1. Go to https://console.cloud.google.com
2. Enable Maps SDK for Android/iOS
3. Create credentials > API Key
4. Add to Android/iOS configuration files

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is for evaluation purposes only.

---

**Note**: This is a candidate evaluation assignment. Please do not share or distribute.
