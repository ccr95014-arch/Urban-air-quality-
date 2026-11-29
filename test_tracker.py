"""
Tests for Development Tracker Dashboard Backend API & Schema Integration
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_tracker_api():
    print("Testing Development Tracker API Endpoint...")
    response = client.get("/api/tracker/status")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data["total_tasks"] == 10
    assert data["completed_tasks"] == 10
    assert data["percentage"] == 100
    assert len(data["tasks"]) == 10

    # Validate all 10 feature task names
    expected_titles = [
        "Real-time AQI with Source and Timestamp",
        "Multi-Agent AI Command Centre",
        "AI Family Air Guardian",
        "Predictive Smog Alerts",
        "AI Safe Route Navigator",
        "What-if Pollution Simulator",
        "Voice Assistant in Hindi",
        "Indoor Air Quality Digital Twin",
        "Community Clean Air Challenge",
        "Offline Emergency Protection Mode",
    ]

    for idx, expected in enumerate(expected_titles, start=1):
        task = next((t for t in data["tasks"] if t["id"] == idx), None)
        assert task is not None, f"Task #{idx} not found"
        assert task["title"] == expected, f"Task #{idx} title mismatch: {task['title']}"
        assert task["priority"] in ["Critical", "High", "Medium"]
        assert task["status"] in ["Completed", "In Progress", "Not Started"]
        assert len(task["subtasks"]) > 0, f"Task #{idx} has no subtasks"
        assert task["lastUpdated"] != ""

    print("✓ All 10 Development Tasks validated with correct schemas & priorities.")
    print("✓ Overall completion calculation verified (100% baseline).")
    print("\n🎉 DEVELOPMENT TRACKER TEST PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    test_tracker_api()
