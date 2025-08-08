from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import random
import math

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class UserSignup(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    initial_investment: float = 1000.0
    signup_date: datetime = Field(default_factory=datetime.utcnow)

class UserSignupCreate(BaseModel):
    name: str
    email: str
    initial_investment: float = 1000.0

class InvestmentUpdate(BaseModel):
    user_id: str
    new_amount: float

class UserLogin(BaseModel):
    email: str

class ProfitData(BaseModel):
    current_value: float
    profit_loss: float
    profit_percentage: float
    market_simulation: float
    fixed_return: float
    time_based_return: float
    last_updated: datetime

class CoachRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    message: str
    status: str = "pending"  # pending, assigned, completed
    created_date: datetime = Field(default_factory=datetime.utcnow)

class CoachRequestCreate(BaseModel):
    user_id: str
    message: str

# Utility functions for profit simulation
def calculate_market_simulation(initial_amount: float, days_since_signup: int) -> float:
    """Simulate realistic market fluctuations"""
    # Random daily volatility between -3% to +3%
    daily_changes = []
    current_value = initial_amount
    
    for day in range(days_since_signup):
        daily_change = random.uniform(-0.03, 0.03)
        # Add some trend (slight upward bias)
        if random.random() < 0.55:
            daily_change = abs(daily_change)
        current_value *= (1 + daily_change)
        daily_changes.append(daily_change)
    
    return current_value

def calculate_fixed_return(initial_amount: float, days_since_signup: int) -> float:
    """Fixed 7% annual return"""
    annual_return = 0.07
    daily_return = annual_return / 365
    return initial_amount * ((1 + daily_return) ** days_since_signup)

def calculate_time_based_return(initial_amount: float, days_since_signup: int) -> float:
    """Compound growth with time-based acceleration"""
    # Starts at 5% annual, increases by 0.1% every 30 days
    base_return = 0.05
    time_bonus = (days_since_signup // 30) * 0.001
    total_annual_return = base_return + time_bonus
    daily_return = total_annual_return / 365
    return initial_amount * ((1 + daily_return) ** days_since_signup)

# API Routes
@api_router.post("/signup", response_model=UserSignup)
async def create_user(user: UserSignupCreate):
    # Check if email already exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_dict = user.dict()
    user_obj = UserSignup(**user_dict)
    await db.users.insert_one(user_obj.dict())
    return user_obj

@api_router.post("/login")
async def login_user(login_data: UserLogin):
    user = await db.users.find_one({"email": login_data.email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Return user data without sensitive info
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "initial_investment": user["initial_investment"],
        "signup_date": user["signup_date"]
    }

@api_router.get("/user/{user_id}")
async def get_user(user_id: str):
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@api_router.get("/profits/{user_id}")
async def get_user_profits(user_id: str):
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate days since signup
    signup_date = user["signup_date"]
    if isinstance(signup_date, str):
        signup_date = datetime.fromisoformat(signup_date.replace('Z', '+00:00'))
    
    days_since_signup = max(1, (datetime.utcnow() - signup_date).days)
    initial_investment = user["initial_investment"]
    
    # Calculate all three types of returns
    market_value = calculate_market_simulation(initial_investment, days_since_signup)
    fixed_value = calculate_fixed_return(initial_investment, days_since_signup)
    time_based_value = calculate_time_based_return(initial_investment, days_since_signup)
    
    # Use average of all three for current value
    current_value = (market_value + fixed_value + time_based_value) / 3
    profit_loss = current_value - initial_investment
    profit_percentage = (profit_loss / initial_investment) * 100
    
    return ProfitData(
        current_value=round(current_value, 2),
        profit_loss=round(profit_loss, 2),
        profit_percentage=round(profit_percentage, 2),
        market_simulation=round(market_value, 2),
        fixed_return=round(fixed_value, 2),
        time_based_return=round(time_based_value, 2),
        last_updated=datetime.utcnow()
    )

@api_router.put("/investment")
async def update_investment(update_data: InvestmentUpdate):
    user = await db.users.find_one({"id": update_data.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update the investment amount
    await db.users.update_one(
        {"id": update_data.user_id},
        {"$set": {"initial_investment": update_data.new_amount}}
    )
    
    return {"message": "Investment amount updated successfully"}

@api_router.post("/coach-request", response_model=CoachRequest)
async def create_coach_request(coach_req: CoachRequestCreate):
    # Check if user exists
    user = await db.users.find_one({"id": coach_req.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    coach_request = CoachRequest(**coach_req.dict())
    await db.coach_requests.insert_one(coach_request.dict())
    return coach_request

@api_router.get("/coach-requests/{user_id}")
async def get_user_coach_requests(user_id: str):
    requests = await db.coach_requests.find({"user_id": user_id}).to_list(100)
    return [CoachRequest(**req) for req in requests]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()