"""
Shared pytest fixtures for FastAPI application tests.

These fixtures support the AAA (Arrange-Act-Assert) testing pattern by providing
clean test data and test client instances for each test.
"""

import pytest
from copy import deepcopy
from fastapi.testclient import TestClient
from src.app import app, activities


# Store the original activities to reset between tests
ORIGINAL_ACTIVITIES = deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    """
    Reset activities to original state before each test.
    
    This fixture ensures test isolation by resetting the global activities
    dictionary before each test, preventing cross-test contamination from
    mutations in the Act phase.
    """
    # Reset before test
    activities.clear()
    activities.update(deepcopy(ORIGINAL_ACTIVITIES))
    yield
    # Cleanup after test (optional, but good practice)
    activities.clear()
    activities.update(deepcopy(ORIGINAL_ACTIVITIES))


@pytest.fixture
def client():
    """
    Provides a TestClient instance for making HTTP requests to the FastAPI app.
    
    This fixture supports the Act phase of AAA testing by providing a preconfigured
    client for all integration tests.
    """
    return TestClient(app)


@pytest.fixture
def sample_activities():
    """
    Provides a clean copy of test activity data for each test.
    
    This fixture supports the Arrange phase of AAA testing by providing isolated
    test data. Each test receives a fresh copy, preventing cross-test contamination.
    """
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        }
    }


@pytest.fixture
def empty_activities():
    """
    Provides an empty activities dictionary for testing edge cases.
    
    This fixture supports the Arrange phase by providing a starting point
    for tests that need to work with minimal or no data.
    """
    return {}


@pytest.fixture
def single_activity():
    """
    Provides a single activity with no participants for testing signup flows.
    
    This fixture supports the Arrange phase by providing an isolated activity
    scenario for focused testing.
    """
    return {
        "Test Activity": {
            "description": "A test activity for signup testing",
            "schedule": "Monday, 1:00 PM - 2:00 PM",
            "max_participants": 5,
            "participants": []
        }
    }
