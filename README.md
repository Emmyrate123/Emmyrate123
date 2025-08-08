# InvestPro - Investment Signup & Dashboard Application

A modern full-stack web application that allows users to sign up for investment services and view their simulated investment profits through a comprehensive dashboard.

## ✨ Features

### Core Functionality
- **User Signup & Authentication**: Simple email-based registration and login system
- **Investment Dashboard**: Real-time portfolio overview with profit/loss tracking
- **Multiple Profit Algorithms**: Three different calculation methods running simultaneously:
  - Market Simulation (realistic market fluctuations)
  - Fixed Return (7% annual return)
  - Time-Based Growth (accelerating compound returns)
- **Editable Investment Amounts**: Users can modify their investment amounts and see updated calculations
- **Human Coach Request System**: Users can request assistance from human investment coaches

### Technical Features
- Modern React 19 frontend with responsive design
- FastAPI backend with comprehensive API endpoints
- MongoDB database for data persistence
- Professional glassmorphism UI design
- Real-time data updates and calculations

## 🏗️ Architecture

```
/app/
├── backend/                    # FastAPI Backend
│   ├── server.py              # Main application with API endpoints
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/                  # React Frontend
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Custom styles
│   │   └── components/ui/    # Shadcn UI components
│   ├── package.json          # Node dependencies
│   └── .env                  # Frontend environment variables
└── README.md                 # This file
```

## 🚀 Quick Start

### Current Environment (Kubernetes/Cloud)
The application is currently running and accessible at:
- **Preview URL**: https://74feca53-dc91-4f49-84ac-ac26bcfd7572.preview.emergentagent.com
- **Backend API**: Same URL with `/api` prefix

**Note**: This is a preview environment URL. For production deployment with a custom domain like "www.investmentpro.com", you would need to deploy the application and configure DNS settings through the Emergent platform.

### Local Development Setup

#### Prerequisites
- Python 3.8+ for backend
- Node.js 16+ for frontend
- MongoDB (local installation or MongoDB Atlas)

#### Backend Setup
```bash
cd backend/
pip install -r requirements.txt

# Configure environment variables
echo "MONGO_URL=mongodb://localhost:27017" > .env
echo "DB_NAME=investpro_db" >> .env

# Start the backend server
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

#### Frontend Setup
```bash
cd frontend/
yarn install

# Configure environment variables
echo "REACT_APP_BACKEND_URL=http://localhost:8001" > .env

# Start the frontend server
yarn start
```

#### Local Development with Custom Domain (Optional)
If you want to use "www.investmentpro.com" locally for development:

```bash
# Add to your hosts file (Windows: C:\Windows\System32\drivers\etc\hosts)
# (Mac/Linux: /etc/hosts)
127.0.0.1 www.investmentpro.com

# Then update your .env files:
# Frontend .env:
REACT_APP_BACKEND_URL=http://www.investmentpro.com:8001

# Access your app at: http://www.investmentpro.com:3000
```

#### MongoDB Setup
```bash
# Install MongoDB locally (Ubuntu/Debian)
sudo apt-get install -y mongodb

# Start MongoDB service
sudo systemctl start mongodb
sudo systemctl enable mongodb

# Verify MongoDB is running
mongo --eval "db.adminCommand('ismaster')"
```

## 🔧 XAMPP/WAMP Alternative Setup

While this application uses FastAPI + React + MongoDB, here's how to adapt it for XAMPP/WAMP:

### Option 1: Using XAMPP with Python
1. Install XAMPP from https://www.apachefriends.org/
2. Install Python and add to PATH
3. Place backend files in `xampp/htdocs/investpro-api/`
4. Install MongoDB separately
5. Configure virtual host in Apache for API routing

### Option 2: Convert to PHP + MySQL
The application can be converted to use PHP backend with MySQL:

```php
// Example PHP API endpoint structure
<?php
// api/signup.php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');

$input = json_decode(file_get_contents('php://input'), true);

// MySQL connection
$mysqli = new mysqli("localhost", "root", "", "investpro_db");

// User signup logic
$name = $input['name'];
$email = $input['email'];
$investment = $input['initial_investment'];

$stmt = $mysqli->prepare("INSERT INTO users (name, email, initial_investment) VALUES (?, ?, ?)");
$stmt->bind_param("ssd", $name, $email, $investment);
$stmt->execute();

echo json_encode(["success" => true, "id" => $mysqli->insert_id]);
?>
```

## 📊 Investment Algorithms

The application implements three sophisticated profit calculation algorithms:

### 1. Market Simulation Algorithm
```python
def calculate_market_simulation(initial_amount, days_since_signup):
    """Simulates realistic market fluctuations with daily volatility"""
    current_value = initial_amount
    for day in range(days_since_signup):
        daily_change = random.uniform(-0.03, 0.03)  # -3% to +3% daily
        if random.random() < 0.55:  # Slight upward bias
            daily_change = abs(daily_change)
        current_value *= (1 + daily_change)
    return current_value
```

### 2. Fixed Return Algorithm
```python
def calculate_fixed_return(initial_amount, days_since_signup):
    """7% annual fixed return compound daily"""
    annual_return = 0.07
    daily_return = annual_return / 365
    return initial_amount * ((1 + daily_return) ** days_since_signup)
```

### 3. Time-Based Growth Algorithm
```python
def calculate_time_based_return(initial_amount, days_since_signup):
    """Accelerating compound growth - starts at 5%, increases 0.1% every 30 days"""
    base_return = 0.05
    time_bonus = (days_since_signup // 30) * 0.001
    total_annual_return = base_return + time_bonus
    daily_return = total_annual_return / 365
    return initial_amount * ((1 + daily_return) ** days_since_signup)
```

## 🔗 API Endpoints

### Authentication
- `POST /api/signup` - Create new user account
- `POST /api/login` - Login with email

### User Management
- `GET /api/user/{user_id}` - Get user details
- `PUT /api/investment` - Update investment amount

### Profit Calculations
- `GET /api/profits/{user_id}` - Get current profit calculations

### Coach System
- `POST /api/coach-request` - Submit coach request
- `GET /api/coach-requests/{user_id}` - Get user's coach requests

## 💾 Database Schema

### Users Collection
```javascript
{
  "id": "uuid-string",
  "name": "User Name",
  "email": "user@email.com",
  "initial_investment": 1000.0,
  "signup_date": "2025-01-08T10:30:00Z"
}
```

### Coach Requests Collection
```javascript
{
  "id": "uuid-string",
  "user_id": "user-uuid",
  "message": "Coach request message",
  "status": "pending|assigned|completed",
  "created_date": "2025-01-08T10:30:00Z"
}
```

## 🎨 UI Components

The frontend uses modern React with Shadcn UI components:
- Glassmorphism design with backdrop blur effects
- Responsive grid layouts
- Professional color scheme (dark theme)
- Smooth transitions and animations
- Form validation and error handling

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Backend API testing
python backend_test.py

# Frontend testing (included in testing framework)
# All core functionality has been tested:
# ✅ User signup and login
# ✅ Profit calculations
# ✅ Investment updates
# ✅ Coach requests
# ✅ UI responsiveness
```

## 🔐 Security Features

- Email validation on signup
- Duplicate email prevention
- UUID-based user identification
- CORS properly configured
- Input validation on all endpoints
- Error handling without sensitive data exposure

## 🌟 Key Highlights

1. **Multiple Profit Simulations**: Three algorithms running simultaneously for comprehensive investment modeling
2. **Real-time Updates**: Instant recalculation when investment amounts are changed
3. **Human Coach Integration**: Built-in system for users to request human guidance
4. **Modern UI/UX**: Professional design with excellent user experience
5. **Full-stack Architecture**: Complete separation of concerns with API-first design
6. **Comprehensive Testing**: All functionality thoroughly tested and verified

## 📱 Responsive Design

The application is fully responsive and tested on:
- Mobile devices (390x844)
- Tablets (768x1024)
- Desktop screens (1920x1080+)

## 🚀 Deployment

The application is already deployed and running in a Kubernetes environment with:
- FastAPI backend on port 8001
- React frontend on port 3000
- MongoDB database integration
- Automatic SSL/TLS termination
- Load balancing and scalability

## 📄 License

This is a demonstration application built for educational purposes.

---

**InvestPro** - Making investment tracking simple and beautiful! 🚀📈
