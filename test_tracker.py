"""
Tests for Development Tracker Dashboard Backend API & Schema Integration
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.main import api_tracker_status
from app.models.schemas import TrackerStatusResponse

async def test_tracker_api():
    print("Testing Development Tracker API Endpoint...")
    res: TrackerStatusResponse = await api_tracker_status()

    assert res.total_tasks == 10, f"Expected 10 tasks, got {res.total_tasks}"
    assert res.completed_tasks == 10
    assert res.percentage == 100
    assert len(res.tasks) == 10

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
        "Offline Emergency Protection Mode"
    ]

    for idx, expected in enumerate(expected_titles, start=1):
        task = next((t for t in res.tasks if t.id == idx), None)
        assert task is not None, f"Task #{idx} not found"
        assert task.title == expected, f"Task #{idx} title mismatch: {task.title}"
        assert task.priority in ["Critical", "High", "Medium"]
        assert task.status in ["Completed", "In Progress", "Not Started"]
        assert len(task.subtasks) > 0, f"Task #{idx} has no subtasks"
        assert task.lastUpdated != ""

    print("✓ All 10 Development Tasks validated with correct schemas & priorities.")
    print("✓ Overall completion calculation verified (100% baseline).")
    print("\n🎉 DEVELOPMENT TRACKER TEST PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(test_tracker_api())
