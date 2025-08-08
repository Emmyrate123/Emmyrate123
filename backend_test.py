import requests
import sys
import json
from datetime import datetime
import time

class InvestProAPITester:
    def __init__(self, base_url="https://74feca53-dc91-4f49-84ac-ac26bcfd7572.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_id = None
        self.test_user_email = f"test_user_{int(time.time())}@test.com"

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def test_signup_new_user(self):
        """Test user signup with new user"""
        print(f"\n🔍 Testing User Signup...")
        
        signup_data = {
            "name": "Jane Doe",
            "email": self.test_user_email,
            "initial_investment": 3000.0
        }
        
        try:
            response = requests.post(f"{self.api_url}/signup", json=signup_data)
            
            if response.status_code == 200:
                data = response.json()
                self.test_user_id = data.get('id')
                
                # Verify response structure
                required_fields = ['id', 'name', 'email', 'initial_investment', 'signup_date']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    return self.log_test("Signup - Response Structure", False, f"Missing fields: {missing_fields}")
                
                # Verify data correctness
                if (data['name'] == signup_data['name'] and 
                    data['email'] == signup_data['email'] and 
                    data['initial_investment'] == signup_data['initial_investment']):
                    return self.log_test("Signup - New User", True, f"User ID: {self.test_user_id}")
                else:
                    return self.log_test("Signup - Data Verification", False, "Response data doesn't match input")
            else:
                return self.log_test("Signup - New User", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Signup - New User", False, f"Exception: {str(e)}")

    def test_signup_duplicate_email(self):
        """Test signup with duplicate email should fail"""
        print(f"\n🔍 Testing Duplicate Email Signup...")
        
        signup_data = {
            "name": "John Duplicate",
            "email": self.test_user_email,  # Same email as previous test
            "initial_investment": 2000.0
        }
        
        try:
            response = requests.post(f"{self.api_url}/signup", json=signup_data)
            
            if response.status_code == 400:
                error_data = response.json()
                if "already registered" in error_data.get('detail', '').lower():
                    return self.log_test("Signup - Duplicate Email", True, "Correctly rejected duplicate email")
                else:
                    return self.log_test("Signup - Duplicate Email", False, f"Wrong error message: {error_data}")
            else:
                return self.log_test("Signup - Duplicate Email", False, f"Expected 400, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Signup - Duplicate Email", False, f"Exception: {str(e)}")

    def test_login_existing_user(self):
        """Test login with existing user"""
        print(f"\n🔍 Testing User Login...")
        
        login_data = {"email": self.test_user_email}
        
        try:
            response = requests.post(f"{self.api_url}/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify response structure
                required_fields = ['id', 'name', 'email', 'initial_investment', 'signup_date']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    return self.log_test("Login - Response Structure", False, f"Missing fields: {missing_fields}")
                
                if data['id'] == self.test_user_id and data['email'] == self.test_user_email:
                    return self.log_test("Login - Existing User", True, f"Successfully logged in user: {data['name']}")
                else:
                    return self.log_test("Login - Data Verification", False, "Login data doesn't match signup data")
            else:
                return self.log_test("Login - Existing User", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Login - Existing User", False, f"Exception: {str(e)}")

    def test_login_nonexistent_user(self):
        """Test login with non-existent user should fail"""
        print(f"\n🔍 Testing Non-existent User Login...")
        
        login_data = {"email": "nonexistent@test.com"}
        
        try:
            response = requests.post(f"{self.api_url}/login", json=login_data)
            
            if response.status_code == 404:
                error_data = response.json()
                if "not found" in error_data.get('detail', '').lower():
                    return self.log_test("Login - Non-existent User", True, "Correctly rejected non-existent user")
                else:
                    return self.log_test("Login - Non-existent User", False, f"Wrong error message: {error_data}")
            else:
                return self.log_test("Login - Non-existent User", False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Login - Non-existent User", False, f"Exception: {str(e)}")

    def test_get_user_profits(self):
        """Test profit calculation for user"""
        print(f"\n🔍 Testing Profit Calculation...")
        
        if not self.test_user_id:
            return self.log_test("Profits - User ID Missing", False, "No test user ID available")
        
        try:
            response = requests.get(f"{self.api_url}/profits/{self.test_user_id}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify response structure
                required_fields = ['current_value', 'profit_loss', 'profit_percentage', 
                                 'market_simulation', 'fixed_return', 'time_based_return', 'last_updated']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    return self.log_test("Profits - Response Structure", False, f"Missing fields: {missing_fields}")
                
                # Verify profit calculations make sense
                current_value = data['current_value']
                profit_loss = data['profit_loss']
                initial_investment = 3000.0  # From signup
                
                # Check if current_value = initial + profit_loss
                if abs((initial_investment + profit_loss) - current_value) < 0.01:
                    # Check if all algorithm values are present and reasonable
                    algorithms = ['market_simulation', 'fixed_return', 'time_based_return']
                    algorithm_values = [data[alg] for alg in algorithms]
                    
                    if all(val > 0 for val in algorithm_values):
                        # Verify current_value is average of three algorithms
                        expected_avg = sum(algorithm_values) / 3
                        if abs(expected_avg - current_value) < 0.01:
                            return self.log_test("Profits - Calculation", True, 
                                               f"Current: ${current_value}, P/L: ${profit_loss}, Algorithms working")
                        else:
                            return self.log_test("Profits - Average Calculation", False, 
                                               f"Expected avg: {expected_avg}, Got: {current_value}")
                    else:
                        return self.log_test("Profits - Algorithm Values", False, f"Invalid algorithm values: {algorithm_values}")
                else:
                    return self.log_test("Profits - Math Verification", False, 
                                       f"Math error: {initial_investment} + {profit_loss} ≠ {current_value}")
            else:
                return self.log_test("Profits - API Call", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Profits - Calculation", False, f"Exception: {str(e)}")

    def test_update_investment(self):
        """Test updating investment amount"""
        print(f"\n🔍 Testing Investment Update...")
        
        if not self.test_user_id:
            return self.log_test("Investment Update - User ID Missing", False, "No test user ID available")
        
        new_amount = 5000.0
        update_data = {
            "user_id": self.test_user_id,
            "new_amount": new_amount
        }
        
        try:
            response = requests.put(f"{self.api_url}/investment", json=update_data)
            
            if response.status_code == 200:
                # Verify the update worked by checking profits again
                time.sleep(1)  # Brief pause
                profits_response = requests.get(f"{self.api_url}/profits/{self.test_user_id}")
                
                if profits_response.status_code == 200:
                    # Check if user data was updated by logging in again
                    login_response = requests.post(f"{self.api_url}/login", json={"email": self.test_user_email})
                    if login_response.status_code == 200:
                        user_data = login_response.json()
                        if user_data['initial_investment'] == new_amount:
                            return self.log_test("Investment Update", True, f"Successfully updated to ${new_amount}")
                        else:
                            return self.log_test("Investment Update - Verification", False, 
                                               f"Expected {new_amount}, got {user_data['initial_investment']}")
                    else:
                        return self.log_test("Investment Update - Login Check", False, "Could not verify update")
                else:
                    return self.log_test("Investment Update - Profits Check", False, "Could not fetch updated profits")
            else:
                return self.log_test("Investment Update", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Investment Update", False, f"Exception: {str(e)}")

    def test_coach_request_creation(self):
        """Test creating a coach request"""
        print(f"\n🔍 Testing Coach Request Creation...")
        
        if not self.test_user_id:
            return self.log_test("Coach Request - User ID Missing", False, "No test user ID available")
        
        coach_data = {
            "user_id": self.test_user_id,
            "message": "I need help with my investment strategy. What should I do with my portfolio?"
        }
        
        try:
            response = requests.post(f"{self.api_url}/coach-request", json=coach_data)
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify response structure
                required_fields = ['id', 'user_id', 'message', 'status', 'created_date']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    return self.log_test("Coach Request - Response Structure", False, f"Missing fields: {missing_fields}")
                
                if (data['user_id'] == self.test_user_id and 
                    data['message'] == coach_data['message'] and 
                    data['status'] == 'pending'):
                    return self.log_test("Coach Request - Creation", True, f"Request ID: {data['id']}")
                else:
                    return self.log_test("Coach Request - Data Verification", False, "Response data doesn't match input")
            else:
                return self.log_test("Coach Request - Creation", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Coach Request - Creation", False, f"Exception: {str(e)}")

    def test_get_coach_requests(self):
        """Test retrieving coach requests for user"""
        print(f"\n🔍 Testing Coach Request Retrieval...")
        
        if not self.test_user_id:
            return self.log_test("Coach Requests - User ID Missing", False, "No test user ID available")
        
        try:
            response = requests.get(f"{self.api_url}/coach-requests/{self.test_user_id}")
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list) and len(data) > 0:
                    # Check the structure of the first request
                    first_request = data[0]
                    required_fields = ['id', 'user_id', 'message', 'status', 'created_date']
                    missing_fields = [field for field in required_fields if field not in first_request]
                    
                    if missing_fields:
                        return self.log_test("Coach Requests - Response Structure", False, f"Missing fields: {missing_fields}")
                    
                    if first_request['user_id'] == self.test_user_id:
                        return self.log_test("Coach Requests - Retrieval", True, f"Found {len(data)} request(s)")
                    else:
                        return self.log_test("Coach Requests - User ID Verification", False, "Wrong user ID in response")
                else:
                    return self.log_test("Coach Requests - Retrieval", True, "No requests found (empty list)")
            else:
                return self.log_test("Coach Requests - Retrieval", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Coach Requests - Retrieval", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting InvestPro API Tests...")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test sequence
        tests = [
            self.test_signup_new_user,
            self.test_signup_duplicate_email,
            self.test_login_existing_user,
            self.test_login_nonexistent_user,
            self.test_get_user_profits,
            self.test_update_investment,
            self.test_coach_request_creation,
            self.test_get_coach_requests
        ]
        
        for test in tests:
            test()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! Backend API is working correctly.")
            return 0
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} test(s) failed. Please check the issues above.")
            return 1

def main():
    tester = InvestProAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())