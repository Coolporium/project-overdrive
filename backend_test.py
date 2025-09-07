#!/usr/bin/env python3
"""
Project Overdrive 2.0 Backend API Test Suite
Tests all backend endpoints with realistic data
"""

import requests
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class ProjectOverdriveAPITester:
    def __init__(self):
        # Get backend URL from environment
        self.base_url = os.environ.get('REACT_APP_BACKEND_URL', 'https://planboard-1.preview.emergentagent.com')
        self.api_url = f"{self.base_url}/api"
        self.headers = {"Content-Type": "application/json"}
        self.auth_token = None
        self.user_id = None
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        self.test_results.append({
            "test": test_name,
            "status": status,
            "success": success,
            "details": details
        })
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
    
    def make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> tuple:
        """Make HTTP request and return (success, response_data, status_code)"""
        url = f"{self.api_url}{endpoint}"
        headers = self.headers.copy()
        
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method.upper() == "POST":
                if params:
                    response = requests.post(url, headers=headers, params=params, timeout=30)
                else:
                    response = requests.post(url, headers=headers, json=data, timeout=30)
            elif method.upper() == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=30)
            elif method.upper() == "PATCH":
                response = requests.patch(url, headers=headers, json=data, timeout=30)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                return False, {"error": "Invalid HTTP method"}, 400
            
            try:
                response_data = response.json()
            except:
                response_data = {"raw_response": response.text}
            
            return response.status_code < 400, response_data, response.status_code
            
        except requests.exceptions.RequestException as e:
            return False, {"error": str(e)}, 0
    
    def test_health_check(self):
        """Test /api/health endpoint"""
        success, data, status_code = self.make_request("GET", "/health")
        
        if success and status_code == 200:
            if data.get("status") == "healthy" and "version" in data:
                self.log_test("Health Check", True, f"API is healthy, version: {data.get('version')}")
            else:
                self.log_test("Health Check", False, "Invalid health response format")
        else:
            self.log_test("Health Check", False, f"Status: {status_code}, Error: {data}")
    
    def test_user_registration(self):
        """Test user registration"""
        import random
        user_data = {
            "email": f"creator{random.randint(1000,9999)}@example.com",
            "name": "Content Creator",
            "timezone": "America/New_York"
        }
        
        success, data, status_code = self.make_request("POST", "/auth/register", user_data)
        
        if success and status_code == 200:
            if data.get("success") and "data" in data:
                auth_data = data["data"]
                if "access_token" in auth_data and "user" in auth_data:
                    self.auth_token = auth_data["access_token"]
                    self.user_id = auth_data["user"]["id"]
                    self.test_email = user_data["email"]  # Store for login test
                    self.log_test("User Registration", True, f"User registered: {auth_data['user']['name']}")
                else:
                    self.log_test("User Registration", False, "Missing token or user data")
            else:
                self.log_test("User Registration", False, "Registration response format invalid")
        else:
            self.log_test("User Registration", False, f"Status: {status_code}, Error: {data}")
    
    def test_user_login(self):
        """Test user login (simplified login)"""
        if not hasattr(self, 'test_email'):
            self.test_email = "creator1234@example.com"
            
        login_params = {
            "email": self.test_email,
            "name": "Content Creator"
        }
        
        success, data, status_code = self.make_request("POST", "/auth/login", params=login_params)
        
        if success and status_code == 200:
            if data.get("success") and "data" in data:
                auth_data = data["data"]
                if "access_token" in auth_data:
                    # Update token for subsequent tests
                    self.auth_token = auth_data["access_token"]
                    self.log_test("User Login", True, f"Login successful for: {auth_data['user']['email']}")
                else:
                    self.log_test("User Login", False, "No access token in response")
            else:
                self.log_test("User Login", False, "Login response format invalid")
        else:
            self.log_test("User Login", False, f"Status: {status_code}, Error: {data}")
    
    def test_get_current_user(self):
        """Test getting current user info"""
        if not self.auth_token:
            self.log_test("Get Current User", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/auth/me")
        
        if success and status_code == 200:
            if "email" in data and "name" in data:
                self.log_test("Get Current User", True, f"User info retrieved: {data['name']}")
            else:
                self.log_test("Get Current User", False, "Invalid user data format")
        else:
            self.log_test("Get Current User", False, f"Status: {status_code}, Error: {data}")
    
    def test_dashboard_stats(self):
        """Test dashboard statistics"""
        if not self.auth_token:
            self.log_test("Dashboard Stats", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/dashboard/stats")
        
        if success and status_code == 200:
            required_fields = ["total_content", "published_content", "total_views", "engagement_rate"]
            if all(field in data for field in required_fields):
                self.log_test("Dashboard Stats", True, 
                    f"Stats: {data['total_content']} content, {data['total_views']} views")
            else:
                self.log_test("Dashboard Stats", False, "Missing required stats fields")
        else:
            self.log_test("Dashboard Stats", False, f"Status: {status_code}, Error: {data}")
    
    def test_analytics_chart(self):
        """Test analytics chart data"""
        if not self.auth_token:
            self.log_test("Analytics Chart", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/dashboard/analytics/chart", 
                                                     params={"days": 7})
        
        if success and status_code == 200:
            if "chart_data" in data and "summary" in data:
                chart_data = data["chart_data"]
                if len(chart_data) == 7:  # 7 days of data
                    self.log_test("Analytics Chart", True, 
                        f"Chart data: {len(chart_data)} days, Total views: {data['summary']['total_views']}")
                else:
                    self.log_test("Analytics Chart", False, f"Expected 7 days, got {len(chart_data)}")
            else:
                self.log_test("Analytics Chart", False, "Missing chart_data or summary")
        else:
            self.log_test("Analytics Chart", False, f"Status: {status_code}, Error: {data}")
    
    def test_ai_insights(self):
        """Test AI insights endpoint"""
        if not self.auth_token:
            self.log_test("AI Insights", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/dashboard/ai-insights")
        
        if success and status_code == 200:
            required_fields = ["content_suggestions", "trending_insights", "schedule_optimization"]
            if all(field in data for field in required_fields):
                suggestions_count = len(data["content_suggestions"])
                insights_count = len(data["trending_insights"])
                self.log_test("AI Insights", True, 
                    f"AI data: {suggestions_count} suggestions, {insights_count} insights")
            else:
                self.log_test("AI Insights", False, "Missing required AI insights fields")
        else:
            self.log_test("AI Insights", False, f"Status: {status_code}, Error: {data}")
    
    def test_quick_stats(self):
        """Test quick stats endpoint"""
        if not self.auth_token:
            self.log_test("Quick Stats", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/dashboard/quick-stats")
        
        if success and status_code == 200:
            required_fields = ["status_distribution", "platform_distribution", "recent_activity"]
            if all(field in data for field in required_fields):
                self.log_test("Quick Stats", True, "Quick stats retrieved successfully")
            else:
                self.log_test("Quick Stats", False, "Missing required quick stats fields")
        else:
            self.log_test("Quick Stats", False, f"Status: {status_code}, Error: {data}")
    
    def test_create_content(self):
        """Test content creation"""
        if not self.auth_token:
            self.log_test("Create Content", False, "No auth token available")
            return
        
        content_data = {
            "title": "Ultimate Guide to Content Creation in 2025",
            "description": "A comprehensive guide covering the latest trends and strategies for content creators",
            "content_type": "video",
            "platform": "youtube",
            "tags": ["content_creation", "youtube", "tutorial", "2025_trends"],
            "duration_minutes": 15
        }
        
        success, data, status_code = self.make_request("POST", "/content/", content_data)
        
        if success and status_code == 200:
            if "id" in data and data.get("title") == content_data["title"]:
                self.content_id = data["id"]  # Store for later tests
                self.log_test("Create Content", True, f"Content created: {data['title']}")
            else:
                self.log_test("Create Content", False, "Invalid content creation response")
        else:
            self.log_test("Create Content", False, f"Status: {status_code}, Error: {data}")
    
    def test_get_content_list(self):
        """Test getting content list"""
        if not self.auth_token:
            self.log_test("Get Content List", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/content/")
        
        if success and status_code == 200:
            if isinstance(data, list):
                self.log_test("Get Content List", True, f"Retrieved {len(data)} content items")
            else:
                self.log_test("Get Content List", False, "Response is not a list")
        else:
            self.log_test("Get Content List", False, f"Status: {status_code}, Error: {data}")
    
    def test_get_specific_content(self):
        """Test getting specific content by ID"""
        if not self.auth_token:
            self.log_test("Get Specific Content", False, "No auth token available")
            return
        
        if not hasattr(self, 'content_id'):
            self.log_test("Get Specific Content", False, "No content ID available")
            return
        
        success, data, status_code = self.make_request("GET", f"/content/{self.content_id}")
        
        if success and status_code == 200:
            if "id" in data and data["id"] == self.content_id:
                self.log_test("Get Specific Content", True, f"Content retrieved: {data['title']}")
            else:
                self.log_test("Get Specific Content", False, "Content ID mismatch")
        else:
            self.log_test("Get Specific Content", False, f"Status: {status_code}, Error: {data}")
    
    def test_update_content(self):
        """Test updating content"""
        if not self.auth_token:
            self.log_test("Update Content", False, "No auth token available")
            return
        
        if not hasattr(self, 'content_id'):
            self.log_test("Update Content", False, "No content ID available")
            return
        
        update_data = {
            "status": "planned",
            "tags": ["content_creation", "youtube", "tutorial", "2025_trends", "updated"]
        }
        
        success, data, status_code = self.make_request("PUT", f"/content/{self.content_id}", update_data)
        
        if success and status_code == 200:
            if data.get("status") == "planned" and "updated" in data.get("tags", []):
                self.log_test("Update Content", True, f"Content updated to status: {data['status']}")
            else:
                self.log_test("Update Content", False, "Update not reflected in response")
        else:
            self.log_test("Update Content", False, f"Status: {status_code}, Error: {data}")
    
    def test_content_suggestions(self):
        """Test AI content suggestions"""
        if not self.auth_token:
            self.log_test("Content Suggestions", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/content/suggestions/ai")
        
        if success and status_code == 200:
            if "suggestions" in data and isinstance(data["suggestions"], list):
                suggestions_count = len(data["suggestions"])
                self.log_test("Content Suggestions", True, f"Retrieved {suggestions_count} AI suggestions")
            else:
                self.log_test("Content Suggestions", False, "Invalid suggestions format")
        else:
            self.log_test("Content Suggestions", False, f"Status: {status_code}, Error: {data}")
    
    def test_create_planning_item(self):
        """Test creating planning item"""
        if not self.auth_token:
            self.log_test("Create Planning Item", False, "No auth token available")
            return
        
        planning_data = {
            "title": "Record YouTube Tutorial Series",
            "description": "Create a 5-part series on content creation fundamentals",
            "item_type": "task",
            "priority": "high",
            "due_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
            "color": "#FF6B6B"
        }
        
        success, data, status_code = self.make_request("POST", "/planning/", planning_data)
        
        if success and status_code == 200:
            if "id" in data and data.get("title") == planning_data["title"]:
                self.planning_id = data["id"]  # Store for later tests
                self.log_test("Create Planning Item", True, f"Planning item created: {data['title']}")
            else:
                self.log_test("Create Planning Item", False, "Invalid planning item response")
        else:
            self.log_test("Create Planning Item", False, f"Status: {status_code}, Error: {data}")
    
    def test_get_planning_items(self):
        """Test getting planning items"""
        if not self.auth_token:
            self.log_test("Get Planning Items", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/planning/")
        
        if success and status_code == 200:
            if isinstance(data, list):
                self.log_test("Get Planning Items", True, f"Retrieved {len(data)} planning items")
            else:
                self.log_test("Get Planning Items", False, "Response is not a list")
        else:
            self.log_test("Get Planning Items", False, f"Status: {status_code}, Error: {data}")
    
    def test_calendar_data(self):
        """Test calendar data endpoint"""
        if not self.auth_token:
            self.log_test("Calendar Data", False, "No auth token available")
            return
        
        start_date = datetime.utcnow().strftime("%Y-%m-%d")
        end_date = (datetime.utcnow() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        params = {"start_date": start_date, "end_date": end_date}
        success, data, status_code = self.make_request("GET", "/planning/calendar", params=params)
        
        if success and status_code == 200:
            if isinstance(data, dict):
                self.log_test("Calendar Data", True, f"Calendar data retrieved for {len(data)} dates")
            else:
                self.log_test("Calendar Data", False, "Invalid calendar data format")
        else:
            self.log_test("Calendar Data", False, f"Status: {status_code}, Error: {data}")
    
    def test_upcoming_items(self):
        """Test upcoming planning items"""
        if not self.auth_token:
            self.log_test("Upcoming Items", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/planning/upcoming", params={"days": 14})
        
        if success and status_code == 200:
            if isinstance(data, list):
                self.log_test("Upcoming Items", True, f"Retrieved {len(data)} upcoming items")
            else:
                self.log_test("Upcoming Items", False, "Response is not a list")
        else:
            self.log_test("Upcoming Items", False, f"Status: {status_code}, Error: {data}")
    
    def test_create_notification(self):
        """Test creating notification"""
        if not self.auth_token:
            self.log_test("Create Notification", False, "No auth token available")
            return
        
        notification_data = {
            "title": "Content Upload Reminder",
            "message": "Don't forget to upload your scheduled video today!",
            "notification_type": "reminder"
        }
        
        success, data, status_code = self.make_request("POST", "/notifications/", notification_data)
        
        if success and status_code == 200:
            if "id" in data and data.get("title") == notification_data["title"]:
                self.notification_id = data["id"]  # Store for later tests
                self.log_test("Create Notification", True, f"Notification created: {data['title']}")
            else:
                self.log_test("Create Notification", False, "Invalid notification response")
        else:
            self.log_test("Create Notification", False, f"Status: {status_code}, Error: {data}")
    
    def test_get_notifications(self):
        """Test getting notifications"""
        if not self.auth_token:
            self.log_test("Get Notifications", False, "No auth token available")
            return
        
        success, data, status_code = self.make_request("GET", "/notifications/")
        
        if success and status_code == 200:
            if isinstance(data, list):
                self.log_test("Get Notifications", True, f"Retrieved {len(data)} notifications")
            else:
                self.log_test("Get Notifications", False, "Response is not a list")
        else:
            self.log_test("Get Notifications", False, f"Status: {status_code}, Error: {data}")
    
    def test_mark_notification_read(self):
        """Test marking notification as read"""
        if not self.auth_token:
            self.log_test("Mark Notification Read", False, "No auth token available")
            return
        
        if not hasattr(self, 'notification_id'):
            self.log_test("Mark Notification Read", False, "No notification ID available")
            return
        
        success, data, status_code = self.make_request("PATCH", f"/notifications/{self.notification_id}/read")
        
        if success and status_code == 200:
            if data.get("read") == True:
                self.log_test("Mark Notification Read", True, "Notification marked as read")
            else:
                self.log_test("Mark Notification Read", False, "Notification not marked as read")
        else:
            self.log_test("Mark Notification Read", False, f"Status: {status_code}, Error: {data}")
    
    def test_delete_content(self):
        """Test deleting content (cleanup)"""
        if not self.auth_token or not hasattr(self, 'content_id'):
            self.log_test("Delete Content", False, "No auth token or content ID available")
            return
        
        success, data, status_code = self.make_request("DELETE", f"/content/{self.content_id}")
        
        if success and status_code == 200:
            if data.get("success") == True:
                self.log_test("Delete Content", True, "Content deleted successfully")
            else:
                self.log_test("Delete Content", False, "Delete operation failed")
        else:
            self.log_test("Delete Content", False, f"Status: {status_code}, Error: {data}")
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Project Overdrive 2.0 Backend API Tests")
        print(f"Testing API at: {self.api_url}")
        print("=" * 60)
        
        # Health and Authentication Tests
        self.test_health_check()
        self.test_user_registration()
        self.test_user_login()
        self.test_get_current_user()
        
        # Dashboard Tests
        self.test_dashboard_stats()
        self.test_analytics_chart()
        self.test_ai_insights()
        self.test_quick_stats()
        
        # Content Management Tests
        self.test_create_content()
        self.test_get_content_list()
        self.test_get_specific_content()
        self.test_update_content()
        self.test_content_suggestions()
        
        # Planning Tests
        self.test_create_planning_item()
        self.test_get_planning_items()
        self.test_calendar_data()
        self.test_upcoming_items()
        
        # Notification Tests
        self.test_create_notification()
        self.test_get_notifications()
        self.test_mark_notification_read()
        
        # Cleanup Tests
        self.test_delete_content()
        
        # Print Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        # Show failed tests
        failed_tests = [result for result in self.test_results if not result["success"]]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"  - {test['test']}: {test['details']}")
        
        print("\n🎉 Backend API testing completed!")

if __name__ == "__main__":
    tester = ProjectOverdriveAPITester()
    tester.run_all_tests()