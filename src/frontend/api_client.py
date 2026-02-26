import requests
import json
from typing import Dict, Any, Optional

API_BASE_URL = "http://127.0.0.1:8000/api/v1/content"


def start_workflow(topic: str) -> Optional[str]:
    """Starts a new workflow and returns the thread_id."""
    try:
        response = requests.post(f"{API_BASE_URL}/start", json={"topic": topic})
        response.raise_for_status()
        return response.json().get("thread_id")
    except Exception as e:
        print(f"Error starting workflow: {e}")
        return None


def get_workflow_state(thread_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves the current state of a workflow."""
    try:
        response = requests.get(f"{API_BASE_URL}/{thread_id}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error getting state: {e}")
        return None


def resume_workflow(thread_id: str, is_approved: bool, feedback: str = "") -> bool:
    """Resumes an interrupted workflow."""
    try:
        payload = {"is_approved": is_approved, "feedback": feedback}
        response = requests.post(f"{API_BASE_URL}/{thread_id}/resume", json=payload)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"Error resuming workflow: {e}")
        return False
