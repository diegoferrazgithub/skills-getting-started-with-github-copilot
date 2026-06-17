"""
Integration tests for FastAPI application endpoints.

These tests use the AAA (Arrange-Act-Assert) pattern to verify API endpoints
work correctly end-to-end through HTTP requests.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


class TestRootEndpoint:
    """Tests for the root endpoint."""
    
    def test_root_endpoint_redirects_to_static(self, client):
        """
        Verify root endpoint redirects to static HTML.
        
        Arrange: Set up test client
        Act: Make GET request to root endpoint
        Assert: Should redirect to /static/index.html
        """
        # Arrange
        expected_status = 307  # Temporary redirect
        
        # Act
        response = client.get("/", follow_redirects=False)
        
        # Assert
        assert response.status_code == expected_status, \
            f"Root should redirect with status {expected_status}, got {response.status_code}"
        assert "/static/index.html" in response.headers.get("location", ""), \
            "Should redirect to /static/index.html"


class TestGetActivitiesEndpoint:
    """Tests for the GET /activities endpoint."""
    
    def test_get_all_activities_returns_success(self, client):
        """
        Verify getting all activities returns success.
        
        Arrange: Set up test client
        Act: Make GET request to /activities
        Assert: Should return 200 OK
        """
        # Arrange
        expected_status = 200
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == expected_status, \
            f"GET /activities should return {expected_status}, got {response.status_code}"
    
    def test_get_all_activities_returns_dictionary(self, client):
        """
        Verify activities endpoint returns a dictionary of activities.
        
        Arrange: Set up test client
        Act: Make GET request and parse JSON
        Assert: Response should be a dictionary
        """
        # Arrange
        # Act
        response = client.get("/activities")
        activities_data = response.json()
        
        # Assert
        assert isinstance(activities_data, dict), \
            f"Activities should be a dictionary, got {type(activities_data)}"
        assert len(activities_data) > 0, \
            "Activities dictionary should not be empty"
    
    def test_get_all_activities_contains_expected_fields(self, client):
        """
        Verify each activity in response has required fields.
        
        Arrange: Get activities response
        Act: Check structure of first activity
        Assert: Should have all required fields
        """
        # Arrange
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        # Act
        response = client.get("/activities")
        activities_data = response.json()
        first_activity = next(iter(activities_data.values()))
        
        # Assert
        actual_fields = set(first_activity.keys())
        assert required_fields.issubset(actual_fields), \
            f"Activity missing required fields. Expected {required_fields}, got {actual_fields}"
    
    def test_get_activities_includes_chess_club(self, client):
        """
        Verify specific activities are returned.
        
        Arrange: Known activity name
        Act: Get all activities
        Assert: Should include Chess Club
        """
        # Arrange
        expected_activity = "Chess Club"
        
        # Act
        response = client.get("/activities")
        activities_data = response.json()
        
        # Assert
        assert expected_activity in activities_data, \
            f"{expected_activity} should be in activities response"


class TestSignupEndpoint:
    """Tests for the POST /activities/{activity_name}/signup endpoint."""
    
    def test_signup_successful_for_new_student(self, client):
        """
        Verify a new student can sign up for an activity.
        
        Arrange: Set up test client and new student email
        Act: Send POST request to signup endpoint
        Assert: Should return 200 and success message
        """
        # Arrange
        activity_name = "Chess Club"
        email = "newstudent@test.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200, \
            f"Signup should return 200, got {response.status_code}"
        response_data = response.json()
        assert "message" in response_data, \
            "Response should contain a message"
        assert email in response_data["message"], \
            f"Message should mention the student email"
    
    def test_signup_duplicate_student_returns_400(self, client):
        """
        Verify attempting to sign up twice returns an error.
        
        Arrange: Student already in activity
        Act: Try to sign up the same student again
        Assert: Should return 400 Bad Request
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in Chess Club
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400, \
            f"Duplicate signup should return 400, got {response.status_code}"
        response_data = response.json()
        assert "detail" in response_data, \
            "Error response should contain detail"
        assert "already signed up" in response_data["detail"].lower(), \
            "Error message should mention already signed up"
    
    def test_signup_nonexistent_activity_returns_404(self, client):
        """
        Verify signing up for non-existent activity returns 404.
        
        Arrange: Non-existent activity name
        Act: Try to sign up for it
        Assert: Should return 404 Not Found
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@test.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404, \
            f"Signup for nonexistent activity should return 404, got {response.status_code}"
        response_data = response.json()
        assert "detail" in response_data, \
            "Error response should contain detail"
        assert "not found" in response_data["detail"].lower(), \
            "Error message should mention not found"
    
    def test_signup_multiple_different_students(self, client):
        """
        Verify multiple different students can sign up.
        
        Arrange: Multiple unique student emails
        Act: Sign up each student
        Assert: All signups should succeed
        """
        # Arrange
        activity_name = "Programming Class"
        students = [
            "student1@test.edu",
            "student2@test.edu",
            "student3@test.edu"
        ]
        
        # Act & Assert
        for email in students:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            assert response.status_code == 200, \
                f"Signup for {email} should return 200, got {response.status_code}"


class TestRemoveEndpoint:
    """Tests for the POST /activities/{activity_name}/remove endpoint."""
    
    def test_remove_existing_participant_succeeds(self, client):
        """
        Verify removing an enrolled participant succeeds.
        
        Arrange: Known participant in activity
        Act: Send POST request to remove endpoint
        Assert: Should return 200 and success message
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Known to be in Chess Club
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200, \
            f"Remove should return 200, got {response.status_code}"
        response_data = response.json()
        assert "message" in response_data, \
            "Response should contain a message"
        assert email in response_data["message"], \
            f"Message should mention the student email"
        assert "removed" in response_data["message"].lower(), \
            "Message should indicate removal"
    
    def test_remove_nonexistent_activity_returns_404(self, client):
        """
        Verify removing from non-existent activity returns 404.
        
        Arrange: Non-existent activity name
        Act: Try to remove from it
        Assert: Should return 404 Not Found
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "student@test.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404, \
            f"Remove from nonexistent activity should return 404, got {response.status_code}"
        response_data = response.json()
        assert "detail" in response_data, \
            "Error response should contain detail"
    
    def test_remove_non_participant_returns_404(self, client):
        """
        Verify removing a non-participant returns 404.
        
        Arrange: Student not enrolled in activity
        Act: Try to remove them
        Assert: Should return 404 Not Found
        """
        # Arrange
        activity_name = "Chess Club"
        email = "notinactivity@test.edu"  # Not in Chess Club
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404, \
            f"Remove non-participant should return 404, got {response.status_code}"
        response_data = response.json()
        assert "detail" in response_data, \
            "Error response should contain detail"
        assert "not found" in response_data["detail"].lower(), \
            "Error message should indicate not found"
    
    def test_remove_then_signup_again(self, client):
        """
        Verify student can re-signup after being removed.
        
        Arrange: Student in activity
        Act: Remove then signup
        Assert: Both operations should succeed
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act - Remove
        remove_response = client.post(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Act - Signup again
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert remove_response.status_code == 200, \
            "Remove should succeed"
        assert signup_response.status_code == 200, \
            "Re-signup should succeed after removal"


class TestEndpointIntegration:
    """Tests for interactions between multiple endpoints."""
    
    def test_signup_appears_in_get_activities(self, client):
        """
        Verify a new signup appears when fetching activities.
        
        Arrange: Get initial activities
        Act: Sign up a new student, then get activities again
        Assert: Student should appear in the activity's participants
        """
        # Arrange
        activity_name = "Programming Class"
        email = "integration@test.edu"
        
        # Act - Sign up
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Act - Get activities
        response = client.get("/activities")
        activities_data = response.json()
        activity = activities_data[activity_name]
        
        # Assert
        assert email in activity["participants"], \
            f"{email} should appear in activity participants after signup"
    
    def test_remove_removes_from_get_activities(self, client):
        """
        Verify a removed student no longer appears in activities.
        
        Arrange: Student in activity
        Act: Remove the student, then get activities
        Assert: Student should not appear in participants
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act - Remove
        client.post(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Act - Get activities
        response = client.get("/activities")
        activities_data = response.json()
        activity = activities_data[activity_name]
        
        # Assert
        assert email not in activity["participants"], \
            f"{email} should not appear in activity after removal"
