"""
Unit tests for FastAPI application business logic.

These tests use the AAA (Arrange-Act-Assert) pattern to verify the core
business logic and validation functions in isolation.
"""

import pytest
from src.app import activities


class TestActivityValidation:
    """Tests for activity existence and data validation."""
    
    def test_activity_exists_in_database(self):
        """
        Verify that activities are properly stored in the database.
        
        Arrange: Use the global activities dictionary
        Act: Check if a known activity exists
        Assert: Confirm the activity is present
        """
        # Arrange
        activity_name = "Chess Club"
        
        # Act
        activity_exists = activity_name in activities
        
        # Assert
        assert activity_exists, f"{activity_name} should exist in activities"
    
    def test_activity_has_required_fields(self):
        """
        Verify that activities have all required data fields.
        
        Arrange: Select a test activity
        Act: Check for presence of required fields
        Assert: All fields should exist
        """
        # Arrange
        activity = activities["Chess Club"]
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        # Act
        activity_fields = set(activity.keys())
        
        # Assert
        assert required_fields.issubset(activity_fields), \
            f"Missing required fields. Expected {required_fields}, got {activity_fields}"
    
    def test_participants_is_list(self):
        """
        Verify that participants field is a list.
        
        Arrange: Get an activity
        Act: Check the type of participants field
        Assert: Should be a list
        """
        # Arrange
        activity = activities["Chess Club"]
        
        # Act
        participants_type = type(activity["participants"])
        
        # Assert
        assert participants_type is list, \
            f"Participants should be a list, got {participants_type}"
    
    def test_max_participants_is_integer(self):
        """
        Verify that max_participants is stored as an integer.
        
        Arrange: Get an activity
        Act: Check the type of max_participants field
        Assert: Should be an integer
        """
        # Arrange
        activity = activities["Programming Class"]
        
        # Act
        max_participants_type = type(activity["max_participants"])
        
        # Assert
        assert max_participants_type is int, \
            f"max_participants should be an integer, got {max_participants_type}"


class TestParticipantManagement:
    """Tests for participant addition and removal logic."""
    
    def test_check_if_participant_already_enrolled(self, sample_activities):
        """
        Verify logic to detect if student is already signed up.
        
        Arrange: Set up an activity with existing participants
        Act: Check if a known participant exists
        Assert: Should find the participant
        """
        # Arrange
        activity = sample_activities["Chess Club"]
        email = "michael@mergington.edu"
        
        # Act
        is_enrolled = email in activity["participants"]
        
        # Assert
        assert is_enrolled, f"{email} should be enrolled in Chess Club"
    
    def test_check_if_new_participant_not_enrolled(self, sample_activities):
        """
        Verify logic to detect if student is not yet signed up.
        
        Arrange: Set up an activity with some participants
        Act: Check if a new email exists
        Assert: Should not find the new participant
        """
        # Arrange
        activity = sample_activities["Chess Club"]
        new_email = "newstudent@mergington.edu"
        
        # Act
        is_enrolled = new_email in activity["participants"]
        
        # Assert
        assert not is_enrolled, f"{new_email} should not be enrolled yet"
    
    def test_add_participant_to_activity(self, sample_activities):
        """
        Verify participant can be added to activity.
        
        Arrange: Set up an activity and a new email
        Act: Add the email to participants
        Assert: Email should be in participants and list should grow
        """
        # Arrange
        activity = sample_activities["Chess Club"]
        original_count = len(activity["participants"])
        new_email = "newstudent@mergington.edu"
        
        # Act
        activity["participants"].append(new_email)
        
        # Assert
        assert new_email in activity["participants"], \
            f"{new_email} should be in participants after addition"
        assert len(activity["participants"]) == original_count + 1, \
            f"Participant count should increase by 1"
    
    def test_remove_participant_from_activity(self, sample_activities):
        """
        Verify participant can be removed from activity.
        
        Arrange: Set up an activity with participants
        Act: Remove a participant
        Assert: Email should no longer be in participants and list should shrink
        """
        # Arrange
        activity = sample_activities["Chess Club"]
        original_count = len(activity["participants"])
        email_to_remove = "michael@mergington.edu"
        
        # Act
        activity["participants"].remove(email_to_remove)
        
        # Assert
        assert email_to_remove not in activity["participants"], \
            f"{email_to_remove} should not be in participants after removal"
        assert len(activity["participants"]) == original_count - 1, \
            f"Participant count should decrease by 1"
    
    def test_capacity_check(self, sample_activities):
        """
        Verify capacity checking logic.
        
        Arrange: Get an activity with capacity info
        Act: Check if current participants exceed max capacity
        Assert: Should correctly evaluate capacity status
        """
        # Arrange
        activity = sample_activities["Chess Club"]
        current_participants = len(activity["participants"])
        max_capacity = activity["max_participants"]
        
        # Act
        is_at_capacity = current_participants >= max_capacity
        has_space = current_participants < max_capacity
        
        # Assert
        assert has_space, "Chess Club should not be at capacity initially"
        assert not is_at_capacity, "is_at_capacity should be False"


class TestActivityData:
    """Tests for activity data structure and content."""
    
    def test_activities_dictionary_not_empty(self):
        """
        Verify that activities database contains data.
        
        Arrange: Reference the global activities dict
        Act: Check if it has entries
        Assert: Should not be empty
        """
        # Arrange & Act
        activities_count = len(activities)
        
        # Assert
        assert activities_count > 0, "Activities database should not be empty"
    
    def test_all_activities_have_descriptions(self):
        """
        Verify all activities have descriptions.
        
        Arrange: Get all activities
        Act: Check each has a description
        Assert: All should have non-empty descriptions
        """
        # Arrange
        activity_list = activities.values()
        
        # Act & Assert
        for activity in activity_list:
            assert "description" in activity, "Activity should have description"
            assert activity["description"], "Description should not be empty"
    
    def test_activities_have_consistent_structure(self):
        """
        Verify all activities follow the same data structure.
        
        Arrange: Define the expected structure
        Act: Check each activity
        Assert: All should match the structure
        """
        # Arrange
        expected_keys = {"description", "schedule", "max_participants", "participants"}
        
        # Act & Assert
        for activity_name, activity_data in activities.items():
            actual_keys = set(activity_data.keys())
            assert actual_keys == expected_keys, \
                f"{activity_name} has inconsistent structure. " \
                f"Expected {expected_keys}, got {actual_keys}"
